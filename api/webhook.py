import os, json, httpx
from http.server import BaseHTTPRequestHandler
from supabase import create_client
from groq import Groq

# ── إعداد الاتصالات (Environment Variables) ──────────────────
# تأكد من إضافة هذه المفاتيح في لوحة تحكم Vercel أو ملف .env محلياً
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_API   = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

# الربط مع قاعدة بيانات Supabase
supabase = create_client(
    os.environ.get("SUPABASE_URL", ""),
    os.environ.get("SUPABASE_KEY", "")
)

# تهيئة عميل Groq للذكاء الاصطناعي
groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

# ── البحث في Supabase (Database Search) ─────────────────────────
def search_products(query: str) -> str:
    """
    يقوم بالبحث عن المنتج في جدول 'market_offers' باستخدام تقنية ilike
    للبحث الجزئي غير الحساس لحالة الأحرف.
    """
    try:
        # البحث في عمود اسم المنتج (product_name)
        result = supabase.table("market_offers") \
            .select("store_name, product_name, offer_price, normal_price, valid_until") \
            .ilike("product_name", f"%{query}%") \
            .execute()

        if not result.data:
            return "لا يوجد منتج بهذا الاسم في قاعدة البيانات حالياً."

        # تنسيق النتائج المسترجعة
        lines = []
        for row in result.data:
            saving = ""
            # حساب الفرق بين السعر الأصلي وسعر العرض (إذا توفر)
            if row.get("normal_price") and row.get("offer_price"):
                diff = float(row["normal_price"]) - float(row["offer_price"])
                if diff > 0:
                    saving = f" (وفر {diff:.1f} ريال)"

            lines.append(
                f"• {row['product_name']} في {row['store_name']}: "
                f"{row['offer_price']} ريال{saving}"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"خطأ في البحث: {str(e)}"

# ── الرد الذكي عبر Groq (AI Reasoning) ───────────────────────
def get_ai_reply(user_message: str, products_info: str) -> str:
    """
    يأخذ رسالة المستخدم ونتائج البحث من القاعدة، ثم يطلب من الذكاء الاصطناعي
    صياغة رد باللهجة السعودية وبأسلوب 'سلتي'.
    """

    system_prompt = """أنت سلتي 🛒، مدير مشتريات شخصي ذكي لعملاء بريدة في السعودية.
شخصيتك: ودود، مباشر، تتكلم باللهجة السعودية الخليجية.
مهمتك: تساعد العميل يلقى أرخص سعر للمنتجات اللي يبيها.

قواعد مهمة:
- لما عندك بيانات منتجات: اعرضها بشكل واضح ومنظم مع المقارنة.
- لما ما في بيانات: اعتذر بلطف واقترح بدائل (توقع أنك لا تملك كل بيانات السوق حالياً).
- الردود قصيرة ومفيدة (مو أكثر من 5 أسطر).
- استخدم إيموجي باعتدال.
- دايم اختم بسؤال تشجيعي مثل "تبي تضيف شي ثاني؟"
"""

    user_content = f"""رسالة العميل: {user_message}

نتائج البحث في قاعدة البيانات:
{products_info}

الرجاء الرد على العميل بناءً على هذه المعلومات."""

    # استدعاء موديل Llama 3 من Groq
    response = groq_client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_content}
        ],
        max_tokens=300,
        temperature=0.7
    )

    return response.choices[0].message.content

# ── إرسال رسالة تيليجرام (Telegram API) ──────────────────────
def send_message(chat_id: int, text: str):
    """يرسل الرد النهائي للمستخدم عبر Telegram API"""
    httpx.post(f"{TELEGRAM_API}/sendMessage", json={
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    })

# ── استخراج الكلمات المفتاحية (Keyword Extraction) ──────────
def extract_keywords(text: str) -> str:
    """
    ينظف رسالة المستخدم من الكلمات الشائعة لاستخلاص اسم المنتج فقط.
    مثال: 'أبي أرز' تتحول إلى 'أرز'.
    """
    stop_words = ["أبي", "ابي", "أبغى", "ابغى", "بغيت", "أريد", "اريد", "كم سعر",
                  "وش سعر", "فين", "وين", "بكم", "احتاج", "عندكم"]
    result = text
    for word in stop_words:
        result = result.replace(word, "").strip()
    return result if result else text

# ── Vercel Handler الرئيسي (Serverless Entrypoint) ────────────
class handler(BaseHTTPRequestHandler):
    """
    هذا الكلاس هو نقطة الدخول لـ Vercel. يعالج طلبات الـ POST القادمة
    من Telegram Webhook.
    """

    def do_POST(self):
        try:
            # قراءة محتوى الرسالة القادمة من تيليجرام
            length  = int(self.headers.get("Content-Length", 0))
            body    = json.loads(self.rfile.read(length))
            message = body.get("message", {})
            chat_id = message.get("chat", {}).get("id")
            text    = message.get("text", "").strip()

            if not chat_id or not text:
                self._respond(200)
                return

            # معالجة أمر البداية /start
            if text == "/start":
                send_message(chat_id,
                    "أهلاً وسهلاً! أنا <b>سلتي</b> 🛒\n"
                    "مدير مشترياتك الشخصي في بريدة.\n\n"
                    "قولي وش تحتاج وأجيب لك أرخص سعر من السوق! 💰"
                )
                self._respond(200)
                return

            # سير العمل: (تنظيف النص -> بحث في القاعدة -> توليد رد ذكي -> إرسال)
            keyword      = extract_keywords(text)
            products_info = search_products(keyword)
            reply        = get_ai_reply(text, products_info)

            send_message(chat_id, reply)

        except Exception as e:
            print(f"Error: {e}")

        self._respond(200)

    def do_GET(self):
        """للتأكد من أن البوت يعمل عند فتح الرابط في المتصفح"""
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Salti bot is running!")

    def _respond(self, code: int):
        self.send_response(code)
        self.end_headers()

    def log_message(self, *args):
        pass  # تعطيل سجلات HTTP الافتراضية لتقليل الضجيج
