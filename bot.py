
import os
import json
import time
import urllib.request
import urllib.parse

TOKEN = os.environ.get("BALE_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BALE_BOT_TOKEN is not set")

BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"

def api(method, data=None):
    url = BASE_URL + method

    if data is None:
        request = urllib.request.Request(url)
    else:
        body = json.dumps(data).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"}
        )

    with urllib.request.urlopen(request, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))

def send_message(chat_id, text, keyboard):
    api("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": {
            "keyboard": keyboard,
            "resize_keyboard": True
        }
    })

def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if text == "/start":
        send_message(
            chat_id,
            "🌍 به بازی جنگ جهانی | فرماندهی خوش آمدید!\n\n"
            "📅 سال شروع بازی: ۱۹۳۹\n\n"
            "برای آغاز فرماندهی، انتخاب کشور را بزنید.",
            [["🌍 انتخاب کشور"]]
        )

    elif text == "🌍 انتخاب کشور":
        send_message(
            chat_id,
            "🌎 قاره موردنظر خود را انتخاب کنید:",
            [
                ["🌏 آسیا", "🌍 اروپا"],
                ["🌍 آفریقا", "🌎 آمریکای شمالی"],
                ["🌎 آمریکای جنوبی", "🌏 اقیانوسیه"],
                ["🔙 بازگشت"]
            ]
        )

    elif text == "🔙 بازگشت":
        send_message(
            chat_id,
            "منوی اصلی بازی:",
            [["🌍 انتخاب کشور"]]
        )

    else:
        send_message(
            chat_id,
            "لطفاً از دکمه‌های منو استفاده کنید.",
            [["🌍 انتخاب کشور"]]
        )

def main():
    offset = 0
    print("Bot started")

    while True:
        try:
            result = api("getUpdates", {
                "offset": offset,
                "timeout": 25
            })

            for update in result.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message")

                if message:
                    handle_message(message)

        except Exception as error:
            print("Error:", error)
            time.sleep(5)

if __name__ == "__main__":
    main()
  
