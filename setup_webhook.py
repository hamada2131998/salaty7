#!/usr/bin/env python3
"""
شغّل هذا الملف مرة واحدة فقط بعد النشر على Vercel
لتسجيل عنوان الـ Webhook مع تيليجرام

الاستخدام:
  python setup_webhook.py
"""

import httpx, os

TELEGRAM_TOKEN = input("أدخل TELEGRAM_TOKEN: ").strip()
VERCEL_URL     = input("أدخل رابط Vercel (مثال: https://salti.vercel.app): ").strip()

webhook_url = f"{VERCEL_URL}/api/webhook"

resp = httpx.post(
    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook",
    json={"url": webhook_url}
)

data = resp.json()
if data.get("ok"):
    print(f"\n✅ تم التسجيل بنجاح!")
    print(f"   الـ Webhook: {webhook_url}")
else:
    print(f"\n❌ فشل التسجيل: {data}")
