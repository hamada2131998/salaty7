# سلتي 🛒 — بوت تيليجرام

مدير مشتريات شخصي لبريدة — يقارن الأسعار ويرد بذكاء.

---

## هيكل الملفات

```
salti-bot/
├── api/
│   └── webhook.py       ← كود البوت الرئيسي
├── requirements.txt     ← المكتبات المطلوبة
├── vercel.json          ← إعدادات Vercel
├── setup_webhook.py     ← يُشغَّل مرة واحدة فقط
└── README.md
```

---

## خطوات النشر (اتبعها بالترتيب)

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
4. قبل النشر، اضغط **"Environment Variables"** وأضف:
   ```
   TELEGRAM_TOKEN   = [قيمتك]
   SUPABASE_URL     = [قيمتك]
   SUPABASE_KEY     = [قيمتك]
   GROQ_API_KEY     = [قيمتك]
   ```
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

## إضافة منتجات لقاعدة البيانات

في Supabase → Table Editor → market_offers، أضف صفوف بهذه الأعمدة:

| العمود | مثال |
|--------|------|
| `store_name` | العثيم |
| `product_name` | أرز هندي 5 كيلو |
| `offer_price` | 17 |
| `normal_price` | 21 |
| `valid_until` | 2025-12-31 |

---

## استكشاف الأخطاء

- **البوت لا يرد**: تحقق من Environment Variables في Vercel
- **خطأ Supabase**: تأكد أن جدول `market_offers` موجود وفيه بيانات
- **خطأ Groq**: تحقق من صحة الـ API Key

---

التكلفة الشهرية: **0 ريال** 🎉
