# سلتي 🛒 — بوت تيليجرام

مدير مشتريات شخصي لبريدة — يقارن الأسعار ويرد بذكاء.

---

## 🏗️ كيف يعمل "سلتي"؟ (Architecture)

يعتمد البوت على أربع ركائز أساسية:
1.  **Telegram Bot API**: واجهة التفاعل مع المستخدم عبر الـ Webhooks.
2.  **Supabase**: قاعدة بيانات تخزن عروض المتاجر في جدول `market_offers`.
3.  **Groq Cloud (LLM)**: يستخدم ذكاء اصطناعي (Llama 3) لتحويل البيانات الجافة إلى ردود ودودة وذكية باللهجة السعودية.
4.  **Vercel Functions**: لاستضافة الكود بشكل مجاني وسريع.

---

## 📂 هيكل الملفات

```
salti-bot/
├── api/
│   └── webhook.py       ← كود البوت الرئيسي ومعالجة الطلبات
├── requirements.txt     ← المكتبات المطلوبة (مع مراعاة توافق النسخ)
├── vercel.json          ← إعدادات Vercel لتوجيه الطلبات لـ api/webhook
├── setup_webhook.py     ← سكربت لربط البوت بـ Vercel (يُشغَّل مرة واحدة)
├── .gitignore           ← استثناء الملفات المؤقتة والبيئية
└── README.md
```

---

## 🚀 خطوات النشر (اتبعها بالترتيب)

### الخطوة ١ — احصل على المفاتيح

| المفتاح | من أين | كيف |
|---------|--------|-----|
| `TELEGRAM_TOKEN` | @BotFather في تيليجرام | أرسل `/newbot` واتبع التعليمات |
| `SUPABASE_URL` | لوحة Supabase → Settings → API | انسخ "Project URL" |
| `SUPABASE_KEY` | لوحة Supabase → Settings → API | انسخ "anon public" key |
| `GROQ_API_KEY` | console.groq.com | أنشئ حساب واطلب API Key مجاني |

---

### الخطوة ٢ — ارفع الكود على GitHub

1. أنشئ repo جديد على github.com
2. ارفع كل الملفات عليه

---

### الخطوة ٣ — انشر على Vercel

1. افتح vercel.com وسجل دخول بحساب GitHub
2. اضغط **"Add New Project"**
3. اختر الـ repo اللي رفعته
4. قبل النشر، اضغط **"Environment Variables"** وأضف المفاتيح الأربعة من الخطوة ١.
5. اضغط **Deploy** وانتظر دقيقة

---

### الخطوة ٤ — سجّل الـ Webhook (مرة واحدة فقط)

بعد ما ينتهي النشر، شغّل هذا الأمر على جهازك:

```bash
python setup_webhook.py
```

أدخل التوكن ورابط Vercel عندما يطلب منك.

---

### الخطوة ٥ — اختبر البوت

افتح تيليجرام، ابحث عن بوتك، وأرسل:
```
/start
```

ثم جرب:
```
أبي أرز
وش سعر الزيت؟
عندكم سكر؟
```

---

## 🗃️ إعداد قاعدة البيانات

في Supabase → SQL Editor، أنشئ الجدول التالي:

```sql
create table market_offers (
  id bigint primary key generated always as identity,
  store_name text not null,
  product_name text not null,
  offer_price float not null,
  normal_price float,
  valid_until date,
  created_at timestamp with time zone default now()
);
```

---

## 🛠️ استكشاف الأخطاء

- **البوت لا يرد**: تحقق من Environment Variables في Vercel.
- **خطأ Supabase**: تأكد أن جدول `market_offers` موجود وفيه بيانات.
- **خطأ Groq**: تحقق من صحة الـ API Key وصلاحيته.

---

التكلفة الشهرية المتوقعة: **0 ريال** (باستخدام الخطط المجانية) 🎉
