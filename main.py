

import os
import time
import requests
from datetime import datetime

BOT_TOKEN = os.getenv("9227445414:AAF0Kx3Ht6VKuoZVAFezQl8KSgHVhDQjJOE")
CHANNEL = "@EXCHANGE8l8"

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN در تنظیمات Railway ثبت نشده است.")

ارزها = {
    "bitcoin": "بیت‌کوین",
    "ethereum": "اتریوم",
    "tether": "تتر",
    "binancecoin": "بایننس‌کوین",
    "solana": "سولانا",
    "ripple": "ریپل",
    "dogecoin": "دوج‌کوین",
    "cardano": "کاردانو",
    "tron": "ترون",
    "the-open-network": "تون‌کوین"
}


def get_prices():
    پاسخ = requests.get(
        "https://nerkh.jahankhahan.shop/data/live.json",
        timeout=20
    )
    پاسخ.raise_for_status()

    نرخ = پاسخ.json()["rates"]
    دلار = float(نرخ["dollar"])
    تتر = float(نرخ["tether"])

    if دلار <= 0 or تتر <= 0:
        raise ValueError("نرخ دلار یا تتر نامعتبر است")

    پاسخ = requests.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={
            "ids": ",".join(ارزها.keys()),
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        },
        timeout=30
    )
    پاسخ.raise_for_status()

    داده = پاسخ.json()
    نتیجه = []

    for شناسه, نام in ارزها.items():
        قیمت = float(داده[شناسه]["usd"])
        تغییر = float(
            داده[شناسه].get("usd_24h_change") or 0
        )

        نتیجه.append({
            "نام": نام,
            "قیمت": قیمت * دلار,
            "تغییر": تغییر
        })

    return دلار, تتر, نتیجه


def انتشار():
    try:
        print("در حال دریافت قیمت‌ها...")

        دلار, تتر, فهرست = get_prices()

        فهرست.sort(
            key=lambda x: x["تغییر"],
            reverse=True
        )

        خطوط = []

        for شماره, ارز in enumerate(فهرست, 1):
            تغییر = ارز["تغییر"]
            علامت = "+" if تغییر >= 0 else ""

            وضعیت = (
                "🟢" if تغییر > 0
                else "🔴" if تغییر < 0
                else "⚪"
            )

            خطوط.append(
                f"{شماره}. <b>{ارز['نام']}</b>\n"
                f"💰 {ارز['قیمت']:,.0f} تومان\n"
                f"{وضعیت} {علامت}{تغییر:.2f}%"
            )

        بیشترین_رشد = فهرست[0]
        بیشترین_افت = فهرست[-1]
        زمان = datetime.now()

        پیام = (
            "🚀 <b>REZA EXCHANGE | V15</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "💱 <b>نرخ ارزهای بازار</b>\n\n"
            f"💵 دلار: {دلار:,.0f} تومان\n"
            f"💲 تتر: {تتر:,.0f} تومان\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📊 <b>۱۰ ارز دیجیتال برتر</b>\n\n"
            + "\n\n".join(خطوط) +
            "\n\n━━━━━━━━━━━━━━━━━━\n"
            "🏆 <b>رتبه‌بندی تغییرات ۲۴ ساعته</b>\n"
            f"📈 بیشترین رشد: {بیشترین_رشد['نام']} "
            f"({بیشترین_رشد['تغییر']:+.2f}%)\n"
            f"📉 بیشترین افت: {بیشترین_افت['نام']} "
            f"({بیشترین_افت['تغییر']:+.2f}%)\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"📅 {زمان.strftime('%Y/%m/%d')}\n"
            f"🕒 {زمان.strftime('%H:%M:%S')}\n"
            "ℹ️ قیمت‌ها تقریبی و جهت اطلاع هستند.\n"
            "© REZA EXCHANGE"
        )

        پاسخ = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data={
                "chat_id": CHANNEL,
                "text": پیام,
                "parse_mode": "HTML"
            },
            timeout=30
        )

        پاسخ.raise_for_status()
        نتیجه = پاسخ.json()

        if نتیجه.get("ok"):
            print("پیام جدید با موفقیت منتشر شد!")
        else:
            print("خطای تلگرام:", نتیجه.get("description"))

    except Exception as خطا:
        print("خطا:", type(خطا).__name__, str(خطا))


print("REZA EXCHANGE V15 روشن شد!")

while True:
    انتشار()
    print("۱۰ دقیقه تا پیام بعدی...")
    time.sleep(600)
    
