import os
import requests
from flask import Flask, request, abort

app = Flask(__name__)

TOKEN = os.environ.get("BALE_BOT_TOKEN")
SECRET = os.environ.get("WEBHOOK_SECRET")
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"

users = {}

COUNTRIES = {
    "آسیا": ["ایران", "ژاپن", "چین", "افغانستان", "ترکیه", "هند"],
    "اروپا": ["آلمان", "فرانسه", "بریتانیا", "ایتالیا", "شوروی", "لهستان"],
    "آفریقا": ["مصر", "اتیوپی", "لیبریا", "آفریقای جنوبی"],
    "آمریکای شمالی": ["آمریکا", "کانادا", "مکزیک"],
    "آمریکای جنوبی": ["برزیل", "آرژانتین", "شیلی"],
    "اقیانوسیه": ["استرالیا", "نیوزیلند"]
}

CONTINENTS = list(COUNTRIES.keys())

def send_message(chat_id, text, keyboard=None):
    data = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        data["reply_markup"] = {
            "keyboard": [[item] for item in keyboard],
            "resize_keyboard": True
        }

    try:
        requests.post(
            BASE_URL + "sendMessage",
            json=data,
            timeout=15
        )
    except requests.RequestException:
        pass


def handle_message(chat_id, text):
    user = users.setdefault(chat_id, {})

    if text in ["/start", "شروع"]:
        user.clear()
        send_message(
            chat_id,
            "🌍 به بازی جنگ جهانی | فرماندهی خوش آمدی!\n\n"
            "سال آغاز بازی: ۱۹۳۹\n"
            "برای انتخاب کشور، یک قاره را انتخاب کن:",
            CONTINENTS
        )
        return

    if text in COUNTRIES:
        user["continent"] = text
        send_message(
            chat_id,
            "کشور مورد نظرت را انتخاب کن:",
            COUNTRIES[text]
        )
        return

    all_countries = [
        country
        for countries in COUNTRIES.values()
        for country in countries
    ]

    if text in all_countries:
        user["country"] = text
        send_message(
            chat_id,
            f"کشور انتخابی: {text}\n"
            "سال بازی: ۱۹۳۹\n\n"
            "آیا فرماندهی این کشور را قبول می‌کنی؟",
            ["تأیید فرماندهی", "انتخاب کشور دیگر"]
        )
        return

    if text == "انتخاب کشور دیگر":
        user.clear()
        send_message(chat_id, "یک قاره انتخاب کن:", CONTINENTS)
        return

    if text == "تأیید فرماندهی" and user.get("country"):
        send_message(
            chat_id,
            f"فرماندهی {user['country']} به تو واگذار شد! 🌍\n\n"
            "به منوی اصلی خوش آمدی.",
            ["اطلاعات کشور", "مسیر کشور", "دیپلماسی",
             "اخبار جهان", "بیانیه کشور", "بازگشت به انتخاب کشور"]
        )
        return

    if text == "اطلاعات کشور" and user.get("country"):
        send_message(
            chat_id,
            f"کشور: {user['country']}\nسال: ۱۹۳۹\n"
            "اطلاعات کامل این کشور در نسخه بعدی اضافه می‌شود."
        )
        return

    if text == "مسیر کشور":
        send_message(chat_id, "بخش مسیر تاریخی کشور به‌زودی اضافه می‌شود.")
        return

    if text == "دیپلماسی":
        send_message(chat_id, "بخش دیپلماسی در نسخه بعدی اضافه می‌شود.")
        return

    if text == "اخبار جهان":
        send_message(chat_id, "هنوز خبری ثبت نشده است.")
        return

    if text == "بیانیه کشور":
        send_message(chat_id, "بخش بیانیه‌ها به‌زودی فعال می‌شود.")
        return

    if text == "بازگشت به انتخاب کشور":
        user.clear()
        send_message(chat_id, "یک قاره انتخاب کن:", CONTINENTS)
        return

    send_message(
        chat_id,
        "از دکمه‌های منو استفاده کن یا دستور /start را بفرست."
    )


@app.get("/")
def home():
    return "Jang Jahani bot is running!", 200


@app.post("/bale-webhook/<secret>")
def webhook(secret):
    if not SECRET or secret != SECRET:
        abort(403)

    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    text = message.get("text", "")

    if chat_id and text:
        handle_message(chat_id, text)

    return "OK", 200


def register_webhook():
    if not TOKEN or not SECRET:
        print("Bot token or webhook secret is missing.")
        return

    service_url = os.environ.get("RENDER_EXTERNAL_URL")
    if not service_url:
        print("Render URL is not available yet.")
        return

    webhook_url = f"{service_url}/bale-webhook/{SECRET}"

    try:
        response = requests.post(
            BASE_URL + "setWebhook",
            data={"url": webhook_url},
            timeout=20
        )
        print("Webhook registration:", response.status_code)
    except requests.RequestException:
        print("Could not register webhook.")


register_webhook()
