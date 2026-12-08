
import os
import time
import requests
from datetime import datetime

# دریافت امن توکن از GitHub Secrets
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

if not BOT_TOKEN:
    raise ValueError("توکن BOT_TOKEN در GitHub Secrets تنظیم نشده است.")

CHANNEL = "@EXCHANGE8l8"

RATE_API = "https://nerkh.jahankhahan.shop/data/live.json"
COINGECKO_API = "https://api.coingecko.com/api/v3/simple/price"

COINS = {
    "bitcoin": "بیت‌کوین",
    "ethereum": "اتریوم",
    "tether": "تتر",
    "binancecoin": "بایننس کوین",
    "solana": "سولانا",
    "ripple": "ریپل",
    "dogecoin": "دوج‌کوین",
    "cardano": "کاردانو",
    "tron": "ترون",
    "the-open-network": "تون‌کوین"
}

session = requests.Session()
session.headers.update({"User-Agent": "REZA-EXCHANGE/1.0"})


def get_prices():
    # دریافت نرخ دلار
    response = session.get(RATE_API, timeout=20)
    response.raise_for_status()

    rates = response.json()["rates"]
    dollar = float(rates["دلار"])

    if dollar <= 0:
        raise ValueError("نرخ دلار نامعتبر است.")

    # دریافت قیمت ارزهای دیجیتال
    response = session.get(
        COINGECKO_API,
        params={
            "ids": ",".join(COINS.keys()),
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        },
        timeout=30
    )
    response.raise_for_status()

    data = response.json()
    results = []

    for coin_id, name in COINS.items():
        if coin_id not in data:
            continue

        usd = float(data[coin_id]["usd"])
        change = float(
            data[coin_id].get("usd_24h_change") or 0
        )

        toman = usd * dollar

        results.append({
            "name": name,
            "price": toman,
            "change": change
        })

    if not results:
        raise ValueError("قیمت هیچ ارزی دریافت نشد.")

    return dollar, results


def publish():
    try:
        print("در حال دریافت قیمت‌ها...")

        dollar, coins = get_prices()

        coins.sort(
            key=lambda x: x["change"],
            reverse=True
        )

        lines = []

        for number, coin in enumerate(coins, 1):
            change = coin["change"]

            if change > 0:
                status = "🟢"
                sign = "+"
            elif change < 0:
                status = "🔴"
                sign = ""
            else:
                status = "⚪"
                sign = ""

            lines.append(
                f"{number}. <b>{coin['name']}</b>\n"
                f"💰 قیمت: {coin['price']:,.0f} تومان\n"
                f"📊 تغییر ۲۴ ساعته: "
                f"{status} {sign}{change:.2f}%"
            )

        now = datetime.now()

        message = (
            "🚀 <b>REZA EXCHANGE | V16</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"💵 نرخ دلار: {dollar:,.0f} تومان\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📊 <b>قیمت ارزهای دیجیتال</b>\n\n"
            + "\n\n".join(lines)
            + "\n\n━━━━━━━━━━━━━━━━━━\n"
            f"📅 تاریخ: {now.strftime('%Y/%m/%d')}\n"
            f"🕒 ساعت: {now.strftime('%H:%M:%S')}\n"
            "ℹ️ قیمت‌ها تقریبی و صرفاً جهت اطلاع هستند.\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "© REZA EXCHANGE"
        )

        response = session.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data={
                "chat_id": CHANNEL,
                "text": message,
                "parse_mode": "HTML"
            },
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        if result.get("ok"):
            print("پیام جدید با موفقیت منتشر شد!")
        else:
            print("خطای تلگرام:", result)

    except Exception as error:
        print("خطا:", type(error).__name__, str(error))


print("REZA EXCHANGE V16 روشن شد!")

while True:
    publish()
    print("۱۰ دقیقه تا پیام بعدی...")
    time.sleep(600)
    
