import os, json, httpx
from http.server import BaseHTTPRequestHandler
from supabase import create_client
from groq import Groq

# ── إعداد الاتصالات ──────────────────────────────────────────
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_API   = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"]
)

groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])

# ── البحث في Supabase ─────────────────────────────────────────
def search_products(query: str) -> str:
    """يبحث عن المنتجات في قاعدة البيانات"""
    try:
        # بحث في اسم المنتج
        result = supabase.table("market_offers") \
            .select("store_name, product_name, offer_price, normal_price, valid_until") \
            .ilike("product_name", f"%{query}%") \
            .execute()

        if not result.data:
            return "لا يوجد منتج بهذا الاسم في قاعدة البيانات حالياً."

        lines = []
        for row in result.data:
            saving = ""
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

# ── الرد الذكي عبر Groq ───────────────────────────────────────
def get_ai_reply(user_message: str, products_info: str) -> str:
    """يولد رداً ذكياً بناءً على رسالة المستخدم وبيانات المنتجات"""

    system_prompt = """أنت سلتي 🛒، مدير مشتريات شخصي ذكي لعملاء بريدة في السعودية.
شخصيتك: ودود، مباشر، تتكلم باللهجة السعودية الخليجية.
مهمتك: تساعد العميل يلقى أرخص سعر للمنتجات اللي يبيها.

قواعد مهمة:
- لما عندك بيانات منتجات: اعرضها بشكل واضح ومنظم مع المقارنة
- لما ما في بيانات: اعتذر بلطف واقترح بدائل
- الردود قصيرة ومفيدة (مو أكثر من 5 أسطر)
- استخدم إيموجي باعتدال
- دايم اختم بسؤال تشجيعي مثل "تبي تضيف شي ثاني؟"
"""

    user_content = f"""رسالة العميل: {user_message}

نتائج البحث في قاعدة البيانات:
{products_info}

الرجاء الرد على العميل بناءً على هذه المعلومات."""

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

# ── إرسال رسالة تيليجرام ─────────────────────────────────────
def send_message(chat_id: int, text: str):
    httpx.post(f"{TELEGRAM_API}/sendMessage", json={
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    })

# ── استخراج الكلمات المفتاحية للبحث ─────────────────────────
def extract_keywords(text: str) -> str:
    """يحاول يستخرج اسم المنتج من رسالة المستخدم"""
    # كلمات شائعة يمكن حذفها
    stop_words = ["أبي", "ابي", "أبغى", "ابغى", "بغيت", "أريد", "اريد", "كم سعر",
                  "وش سعر", "فين", "وين", "بكم", "احتاج", "عندكم"]
    result = text
    for word in stop_words:
        result = result.replace(word, "").strip()
    return result if result else text

# ── Vercel Handler الرئيسي ────────────────────────────────────
class handler(BaseHTTPRequestHandler):

    def do_POST(self):
        try:
            length  = int(self.headers.get("Content-Length", 0))
            body    = json.loads(self.rfile.read(length))
            message = body.get("message", {})
            chat_id = message.get("chat", {}).get("id")
            text    = message.get("text", "").strip()

            if not chat_id or not text:
                self._respond(200)
                return

            # ── أوامر خاصة ──────────────────────────────────
            if text == "/start":
                send_message(chat_id,
                    "أهلاً وسهلاً! أنا <b>سلتي</b> 🛒\n"
                    "مدير مشترياتك الشخصي في بريدة.\n\n"
                    "قولي وش تحتاج وأجيب لك أرخص سعر من السوق! 💰"
                )
                self._respond(200)
                return

            # ── البحث عن المنتج ──────────────────────────────
            keyword      = extract_keywords(text)
            products_info = search_products(keyword)
            reply        = get_ai_reply(text, products_info)

            send_message(chat_id, reply)

        except Exception as e:
            print(f"Error: {e}")

        self._respond(200)

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Salti bot is running!")

    def _respond(self, code: int):
        self.send_response(code)
        self.end_headers()

    def log_message(self, *args):
        pass  # تعطيل السجلات الافتراضية
