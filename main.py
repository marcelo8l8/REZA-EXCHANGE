
        
    
import os
import time
import requests
from datetime import datetime

# تنظیمات اصلی
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CHANNEL = "@EXCHANGE8l8"

API = "https://nerkhara.com/api/v1/latest.json"

session = requests.Session()
session.headers.update({
    "User-Agent": "REZA-EXCHANGE/18.0"
})

# ۱۰ رمزارز جدید
CRYPTO = {
    "bitcoin": "بیت‌کوین",
    "ethereum": "اتریوم",
    "tether": "تتر",
    "sol": "سولانا",
    "xrp": "ریپل",
    "bnb": "بایننس‌کوین",
    "doge": "دوج‌کوین",
    "ltc": "لایت‌کوین",
    "trx": "ترون",
    "ada": "کاردانو",
    "ton": "تون‌کوین",
    "dot": "پولکادات",
    "bch": "بیت‌کوین‌کش"
}


def get_data():
    response = session.get(API, timeout=30)
    response.raise_for_status()

    data = response.json()
    items = data.get("items")

    if not isinstance(items, list):
        raise ValueError("ساختار اطلاعات API معتبر نیست")

    return {
        item.get("id"): item
        for item in items
        if item.get("id")
    }


def get_price(data, symbol):
    item = data.get(symbol)

    if not item:
        raise ValueError(f"قیمت {symbol} پیدا نشد")

    if item.get("stale", False):
        raise ValueError(f"قیمت {symbol} قدیمی است")

    price = item.get("price")

    if price is None or float(price) <= 0:
        raise ValueError(f"قیمت {symbol} معتبر نیست")

    return float(price)


def money(value):
    return f"{round(value):,}"


def change_text(value):
    if value is None:
        return "نامشخص"

    value = float(value)
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.2f}%"


def get_crypto_price(item, usdt_price):
    # اولویت با قیمت مستقیم تومانی
    local_price = item.get("price_irt")

    if local_price is not None and float(local_price) > 0:
        return float(local_price)

    # در غیر این صورت تبدیل قیمت USDT به تومان
    usd_price = float(item["price"])
    return usd_price * usdt_price


def build_message(data):
    # ارزها و طلا
    dollar = get_price(data, "usd")
    euro = get_price(data, "eur")
    dirham = get_price(data, "aed")
    gold = get_price(data, "gold-18k")
    usdt_price = get_price(data, "usdt")

    message = (
        "🚀 <b>REZA EXCHANGE | V18</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💱 <b>نرخ ارزها</b>\n\n"
        f"🇺🇸 دلار: {money(dollar)} تومان\n"
        f"🇪🇺 یورو: {money(euro)} تومان\n"
        f"🇦🇪 درهم: {money(dirham)} تومان\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🪙 <b>قیمت طلا</b>\n\n"
        f"🥇 طلای ۱۸ عیار (هر گرم): "
        f"{money(gold)} تومان\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "📊 <b>قیمت رمزارزها</b>\n"
    )

    missing = []

    for coin_id, name in CRYPTO.items():
        item = data.get(coin_id)

        try:
            if not item or item.get("stale", False):
                raise ValueError("قیمت موجود نیست یا قدیمی است")

            price = get_crypto_price(item, usdt_price)
            change = change_text(item.get("change_pct"))

            message += (
                f"\n🔹 <b>{name}</b>\n"
                f"💰 {money(price)} تومان\n"
                f"📈 تغییر ۲۴ ساعته: {change}\n"
            )

        except Exception as e:
            print(f"خطا در {name}:", e)
            missing.append(name)

    now = datetime.now().strftime("%Y/%m/%d - %H:%M")

    message += (
        "\n━━━━━━━━━━━━━━━━━━\n"
        f"🕒 زمان انتشار: {now}\n"
        "ℹ️ قیمت‌ها تقریبی و صرفاً جهت اطلاع هستند.\n"
        "© REZA EXCHANGE"
    )

    if missing:
        print("قیمت‌های دریافت‌نشده:", ", ".join(missing))

    return message


def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = session.post(
        url,
        data={
            "chat_id": CHANNEL,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(str(result))

    return True


def publish():
    print("در حال دریافت اطلاعات بازار...")

    data = get_data()

    print("اطلاعات دریافت شد.")
    message = build_message(data)

    print("در حال ارسال پیام به تلگرام...")
    send_message(message)

    print("پیام V18 با موفقیت منتشر شد!")


def main():
    if not BOT_TOKEN:
        print("خطا: BOT_TOKEN در GitHub Secrets تنظیم نشده!")
        return

    print("REZA EXCHANGE V18 روشن شد!")

    while True:
        try:
            publish()

        except Exception as e:
            print("خطا:", repr(e))

        print("۱۰ دقیقه تا انتشار بعدی...")
        time.sleep(600)


if __name__ == "__main__":
    main()
        
