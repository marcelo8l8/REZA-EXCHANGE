
        
import os
import time
import requests
from datetime import datetime

# تنظیمات
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CHANNEL = "@EXCHANGE8l8"

NERKHARA_URL = "https://nerkhara.com/api/v1/latest/usd.json"
BACKUP_URL = (
    "https://raw.githubusercontent.com/iran-market/"
    "iran-market.github.io/main/data/popular.json"
)
COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

session = requests.Session()
session.headers.update({
    "User-Agent": "REZA-EXCHANGE/17.0"
})


def get_json(url, params=None):
    response = session.get(
        url, params=params, timeout=25
    )
    response.raise_for_status()
    return response.json()


def get_dollar_rate():
    # منبع اول: NerkhAra
    try:
        data = get_json(NERKHARA_URL)
        item = data["item"]

        price = float(item["price"])
        if price > 0 and not item.get("stale", False):
            return price, "NerkhAra"
    except Exception as e:
        print("منبع اول دلار در دسترس نیست:", e)

    # منبع دوم: Iran Market
    try:
        data = get_json(BACKUP_URL)

        if data.get("meta", {}).get("stale", False):
            raise ValueError("اطلاعات منبع دوم قدیمی است")

        for item in data["data"]:
            if item.get("symbol") == "USD_IRR_FREE":
                price = float(item["price"])

                if price > 0 and not item.get("stale", False):
                    return price, "Iran Market"

        raise ValueError("قیمت دلار پیدا نشد")

    except Exception as e:
        print("منبع دوم دلار هم در دسترس نیست:", e)
        raise RuntimeError("هیچ منبع معتبری برای دلار در دسترس نیست")


def get_crypto_prices(dollar):
    data = get_json(
        COINGECKO_URL,
        params={
            "ids": "bitcoin,ethereum,tether",
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        }
    )

    result = {}

    names = {
        "bitcoin": "بیت‌کوین",
        "ethereum": "اتریوم",
        "tether": "تتر"
    }

    for coin_id, name in names.items():
        usd = float(data[coin_id]["usd"])
        toman = usd * dollar
        change = data[coin_id].get("usd_24h_change")

        result[name] = {
            "price": toman,
            "change": change
        }

    return result


def money(value):
    return f"{round(value):,}"


def change_text(value):
    if value is None:
        return "نامشخص"

    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.2f}%"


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
    print("در حال دریافت نرخ دلار...")

    dollar, source = get_dollar_rate()
    print("نرخ دلار دریافت شد:", dollar)

    print("در حال دریافت قیمت ارزهای دیجیتال...")
    coins = get_crypto_prices(dollar)

    now = datetime.now().strftime("%Y/%m/%d - %H:%M")

    message = (
        "🚀 <b>REZA EXCHANGE | V17</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"💵 <b>دلار آزاد:</b> {money(dollar)} تومان\n"
        "━━━━━━━━━━━━━━━━━━\n"
    )

    for name, info in coins.items():
        message += (
            f"\n🪙 <b>{name}</b>\n"
            f"💰 قیمت: {money(info['price'])} تومان\n"
            f"📊 تغییر ۲۴ ساعته: "
            f"{change_text(info['change'])}\n"
        )

    message += (
        "\n━━━━━━━━━━━━━━━━━━\n"
        f"📡 منبع نرخ دلار: {source}\n"
        f"🕒 زمان انتشار: {now}\n"
        "ℹ️ قیمت‌ها تقریبی و صرفاً جهت اطلاع هستند.\n"
        "© REZA EXCHANGE"
    )

    send_message(message)
    print("پیام جدید با موفقیت منتشر شد!")


def main():
    if not BOT_TOKEN:
        print("خطا: کلید BOT_TOKEN در GitHub Secrets تنظیم نشده!")
        return

    print("REZA EXCHANGE V17 روشن شد!")

    while True:
        try:
            publish()

        except Exception as e:
            print("خطا در انتشار:", repr(e))

        print("۱۰ دقیقه تا بررسی و انتشار بعدی...")
        time.sleep(600)


if __name__ == "__main__":
    main()
    
