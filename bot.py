import os
import time
import requests

TOKEN = os.getenv("BALE_BOT_TOKEN")
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"

# کشورهای جهان، دسته‌بندی‌شده بر اساس قاره
COUNTRIES = {
    "آسیا": [
        "ایران", "افغانستان", "پاکستان", "هند", "چین", "ژاپن",
        "کره شمالی", "کره جنوبی", "روسیه", "ترکیه", "عراق",
        "عربستان سعودی", "سوریه", "لبنان", "اردن", "فلسطین",
        "اسرائیل", "یمن", "عمان", "امارات", "قطر", "بحرین",
        "کویت", "قزاقستان", "ازبکستان", "ترکمنستان", "تاجیکستان",
        "قرقیزستان", "مغولستان", "نپال", "بوتان", "بنگلادش",
        "سریلانکا", "مالدیو", "میانمار", "تایلند", "لائوس",
        "کامبوج", "ویتنام", "مالزی", "سنگاپور", "اندونزی",
        "فیلیپین", "برونئی", "تیمور شرقی", "ارمنستان",
        "آذربایجان", "گرجستان", "قبرس"
    ],

    "اروپا": [
        "آلمان", "فرانسه", "بریتانیا", "ایتالیا", "اسپانیا",
        "پرتغال", "لهستان", "هلند", "بلژیک", "لوکزامبورگ",
        "سوئیس", "اتریش", "دانمارک", "سوئد", "نروژ", "فنلاند",
        "ایسلند", "ایرلند", "یونان", "بلغارستان", "رومانی",
        "مجارستان", "چک", "اسلواکی", "اوکراین", "بلاروس",
        "لیتوانی", "لتونی", "استونی", "مولداوی", "کرواسی",
        "صربستان", "بوسنی و هرزگوین", "اسلوونی", "مونته‌نگرو",
        "مقدونیه شمالی", "آلبانی", "کوزوو", "مالت", "آندورا",
        "موناکو", "لیختن‌اشتاین", "سان‌مارینو", "واتیکان"
    ],

    "آفریقا": [
        "مصر", "لیبی", "تونس", "الجزایر", "مراکش", "سودان",
        "سودان جنوبی", "اتیوپی", "اریتره", "جیبوتی", "سومالی",
        "کنیا", "اوگاندا", "تانزانیا", "رواندا", "بوروندی",
        "جمهوری دموکراتیک کنگو", "کنگو", "گابن", "کامرون",
        "نیجریه", "غنا", "ساحل عاج", "سنگال", "گامبیا",
        "گینه", "گینه بیسائو", "سیرالئون", "لیبریا",
        "بورکینافاسو", "مالی", "نیجر", "چاد",
        "جمهوری آفریقای مرکزی", "توگو", "بنین",
        "گینه استوایی", "آنگولا", "زامبیا", "مالاوی",
        "موزامبیک", "زیمبابوه", "نامیبیا", "بوتسوانا",
        "آفریقای جنوبی", "لسوتو", "اسواتینی", "ماداگاسکار",
        "موریس", "سیشل", "کومور", "کیپ ورد",
        "سائوتومه و پرنسیپ"
    ],

    "آمریکای شمالی": [
        "آمریکا", "کانادا", "مکزیک", "گواتمالا", "بلیز",
        "هندوراس", "السالوادور", "نیکاراگوئه", "کاستاریکا",
        "پاناما", "کوبا", "جامائیکا", "هائیتی",
        "جمهوری دومینیکن", "باهاما", "باربادوس",
        "ترینیداد و توباگو", "دومینیکا", "گرنادا",
        "آنتیگوا و باربودا", "سنت لوسیا",
        "سنت کیتس و نویس", "سنت وینسنت و گرنادین‌ها"
    ],

    "آمریکای جنوبی": [
        "برزیل", "آرژانتین", "شیلی", "پرو", "بولیوی",
        "پاراگوئه", "اروگوئه", "اکوادور", "کلمبیا",
        "ونزوئلا", "گویان", "سورینام"
    ],

    "اقیانوسیه": [
        "استرالیا", "نیوزیلند", "پاپوآ گینه نو",
        "فیجی", "ساموآ", "تونگا", "وانواتو",
        "جزایر سلیمان", "کیریباتی", "میکرونزی",
        "جزایر مارشال", "پالائو", "نائورو", "تووالو"
    ]
}

users = {}
PAGE_SIZE = 12


def send(chat_id, message, keyboard=None):
    data = {"chat_id": chat_id, "text": message}

    if keyboard:
        data["reply_markup"] = {
            "keyboard": keyboard,
            "resize_keyboard": True
        }

    response = requests.post(
        BASE_URL + "sendMessage",
        json=data,
        timeout=30
    )
    response.raise_for_status()


def continent_keyboard():
    return [[name] for name in COUNTRIES]


def country_keyboard(continent, page):
    countries = COUNTRIES[continent]
    start = page * PAGE_SIZE
    selected = countries[start:start + PAGE_SIZE]

    keyboard = [
        selected[i:i + 2]
        for i in range(0, len(selected), 2)
    ]

    controls = []
    if page > 0:
        controls.append("صفحه قبل")
    if start + PAGE_SIZE < len(countries):
        controls.append("صفحه بعد")

    if controls:
        keyboard.append(controls)

    keyboard.append(["بازگشت به قاره‌ها"])
    return keyboard


def handle(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if text == "/start":
        users[chat_id] = {
            "continent": None,
            "page": 0,
            "country": None
        }

        send(
            chat_id,
            "🌍 به بازی جنگ جهانی | فرماندهی خوش آمدی!\n"
            "📅 سال بازی: ۱۹۳۹\n\n"
            "ابتدا قاره مورد نظرت را انتخاب کن:",
            continent_keyboard()
        )
        return

    user = users.get(chat_id)

    if not user:
        send(chat_id, "برای شروع بازی دستور /start را بفرست.")
        return

    # انتخاب قاره
    if text in COUNTRIES:
        user["continent"] = text
        user["page"] = 0

        send(
            chat_id,
            f"🌍 قاره {text} انتخاب شد.\n"
            "حالا کشور مورد نظرت را انتخاب کن:",
            country_keyboard(text, 0)
        )
        return

    # صفحه بعد کشورهای قاره
    if text == "صفحه بعد" and user["continent"]:
        user["page"] += 1
        send(
            chat_id,
            "کشور مورد نظرت را انتخاب کن:",
            country_keyboard(user["continent"], user["page"])
        )
        return

    # صفحه قبل کشورهای قاره
    if text == "صفحه قبل" and user["continent"]:
        user["page"] = max(0, user["page"] - 1)
        send(
            chat_id,
            "کشور مورد نظرت را انتخاب کن:",
            country_keyboard(user["continent"], user["page"])
        )
        return

    # بازگشت به انتخاب قاره
    if text == "بازگشت به قاره‌ها":
        user["continent"] = None
        user["page"] = 0
        send(
            chat_id,
            "قاره مورد نظرت را انتخاب کن:",
            continent_keyboard()
        )
        return

    # انتخاب کشور
    continent = user["continent"]

    if continent and text in COUNTRIES[continent]:
        user["country"] = text

        send(
            chat_id,
            f"🏳️ کشور انتخابی: {text}\n"
            f"🌍 قاره: {continent}\n"
            "📅 سال بازی: ۱۹۳۹\n\n"
            "آیا فرماندهی این کشور را قبول می‌کنی؟",
            [["تأیید فرماندهی"], ["انتخاب دوباره"]]
        )
        return

    if text == "انتخاب دوباره":
        user["continent"] = None
        send(
            chat_id,
            "ابتدا قاره را انتخاب کن:",
            continent_keyboard()
        )
        return

    if text == "تأیید فرماندهی" and user["country"]:
        send(
            chat_id,
            f"🎖️ فرماندهی {user['country']} آغاز شد!\n"
            "به منوی اصلی بازی خوش آمدی.",
            [
                ["اطلاعات کشور", "مدیریت کشور"],
                ["اقتصاد", "دیپلماسی"],
                ["اخبار", "بیانیه‌ها"],
                ["رضایت مردم", "کد هدیه"],
                ["تغییر کشور"]
            ]
        )
        return

    if text == "تغییر کشور":
        user["continent"] = None
        user["country"] = None
        user["page"] = 0
        send(
            chat_id,
            "قاره جدید را انتخاب کن:",
            continent_keyboard()
        )
        return

    send(chat_id, "لطفاً از دکمه‌های نمایش‌داده‌شده استفاده کن.")


def main():
    if not TOKEN:
        raise RuntimeError("BALE_BOT_TOKEN تنظیم نشده است.")

    offset = 0

    while True:
        try:
            response = requests.get(
                BASE_URL + "getUpdates",
                params={"offset": offset, "timeout": 25},
                timeout=35
            )
            response.raise_for_status()
            result = response.json()

            for update in result.get("result", []):
                offset = update["update_id"] + 1

                if update.get("message"):
                    handle(update["message"])

        except Exception as error:
            print("خطا:", error)
            time.sleep(3)


if __name__ == "__main__":
    main()
