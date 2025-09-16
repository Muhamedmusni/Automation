import time
import requests
import json
import os

BOT_TOKEN = "8441277197:AAFWBYiz9kIn3ZeplsG5U3G-EVE1PniZfXc"      
CHAT_ID = "7612756805"            
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

REMINDERS_FILE_PATH = os.path.expanduser("~/reminders.json")

if os.path.exists(REMINDERS_FILE_PATH):
    with open(REMINDERS_FILE_PATH, "r") as f:
        reminders = json.load(f)
else:
    reminders = []
    with open(REMINDERS_FILE_PATH, "w") as f:
        json.dump(reminders, f, indent=4)

def save_reminders():
    """Save reminders to JSON file"""
    with open(REMINDERS_FILE_PATH, "w") as f:
        json.dump(reminders, f, indent=4)

def send_message(text):
    """Send a Telegram message"""
    url = f"{API_URL}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text}
    requests.post(url, data=payload)

def get_updates(offset=None):
    """Fetch new updates/messages from Telegram"""
    url = f"{API_URL}/getUpdates"
    params = {"timeout": 10, "offset": offset}
    response = requests.get(url, params=params).json()
    return response.get("result", [])

def handle_command(text):
    """Process user commands from Telegram"""
    global reminders
    parts = text.strip().split(" ", 2)

    if text.startswith("/add"):
        if len(parts) < 3:
            send_message("⚠️ Usage: /add HH:MM Reminder text")
            return
        time_str, msg = parts[1], parts[2]
        reminders.append({"time": time_str, "message": msg})
        save_reminders()
        send_message(f"✅ Reminder added at {time_str}: {msg}")

    elif text.startswith("/list"):
        if not reminders:
            send_message("📭 No reminders set.")
        else:
            msg = "⏰ Your reminders:\n"
            for i, r in enumerate(reminders, 1):
                msg += f"{i}. {r['time']} → {r['message']}\n"
            send_message(msg)

    elif text.startswith("/delete"):
        if len(parts) < 2 or not parts[1].isdigit():
            send_message("⚠️ Usage: /delete <number>")
            return
        index = int(parts[1]) - 1
        if 0 <= index < len(reminders):
            removed = reminders.pop(index)
            save_reminders()
            send_message(f"🗑 Deleted reminder: {removed['time']} → {removed['message']}")
        else:
            send_message("❌ Invalid reminder number.")

    elif text.startswith("/help"):
        send_message(
            "📌 Commands:\n"
            "/add HH:MM Reminder text → Add new reminder\n"
            "/list → Show all reminders\n"
            "/delete <number> → Delete reminder\n"
            "/help → Show this menu"
        )

    else:
        send_message("❓ Unknown command. Type /help for options.")

# 🔹 Main loop
print("Reminder bot started...")
last_update_id = None
sent_today = set()  # Track sent reminders to avoid duplicates

while True:
    # 1) Handle new commands
    updates = get_updates(last_update_id)
    for update in updates:
        last_update_id = update["update_id"] + 1
        if "message" in update and "text" in update["message"]:
            chat_id = str(update["message"]["chat"]["id"])
            if chat_id == CHAT_ID:  # only respond to you
                text = update["message"]["text"]
                handle_command(text)

    # 2) Check reminders
    now = time.strftime("%H:%M")
    today_key = time.strftime("%Y-%m-%d")  # Reset each day
    for i, reminder in enumerate(reminders):
        key = f"{today_key}-{i}-{reminder['time']}"
        if reminder["time"] == now and key not in sent_today:
            send_message(f"🔔 Reminder: {reminder['message']}")
            sent_today.add(key)

    time.sleep(5)
