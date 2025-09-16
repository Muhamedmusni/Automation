import json
from datetime import datetime, time as dt_time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import urllib.parse

# --- IMPORTANT: CONFIGURATION ---
# Replace with your PythonAnywhere username
PYTHONANYWHERE_USERNAME = "YourPythonAnywhereUsername"
# The full path to your reminders file on PythonAnywhere
REMINDERS_FILE_PATH = f"/home/{PYTHONANYWHERE_USERNAME}/reminders.json"
# The URL of your web app (you'll get this in the final steps)
WEB_APP_URL = f"http://{PYTHONANYWHERE_USERNAME}.pythonanywhere.com"

def load_reminders():
    """Loads reminders from the JSON file."""
    with open(REMINDERS_FILE_PATH, 'r') as f:
        return json.load(f)

def save_reminders(reminders):
    """Saves reminders back to the JSON file."""
    with open(REMINDERS_FILE_PATH, 'w') as f:
        json.dump(reminders, f, indent=2)

def send_whatsapp_message(phone_number, message):
    """Sends a WhatsApp message using Selenium."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(f"user-data-dir=/home/{PYTHONANYWHERE_USERNAME}/whatsapp_profile")
    
    service = Service(executable_path='/usr/bin/chromedriver')
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        encoded_message = urllib.parse.quote(message)
        url = f"https://web.whatsapp.com/send?phone={phone_number}&text={encoded_message}"
        driver.get(url)
        
        wait = WebDriverWait(driver, 60)
        send_button_xpath = '//button[@aria-label="Send"]'
        send_button = wait.until(EC.element_to_be_clickable((By.XPATH, send_button_xpath)))
        time.sleep(2)
        send_button.click()
        print(f"Message sent successfully to {phone_number}!")
        time.sleep(5)
    except Exception as e:
        print(f"Failed to send message: {e}")
        driver.save_screenshot('whatsapp_error.png')
    finally:
        driver.quit()

def check_and_send_reminders():
    """The main logic to check and process all reminders."""
    now = datetime.now()
    reminders = load_reminders()
    
    # Reset monthly reminders at the start of a new month
    if now.day == 1:
        for r in reminders:
            if r['type'] == 'monthly':
                r['status'] = 'pending'

    something_changed = False
    for reminder in reminders:
        if reminder['status'] == 'pending':
            reminder_time = dt_time.fromisoformat(reminder['time'])
            is_due = False

            # Check if the reminder is due today
            if reminder['type'] == 'one-time':
                reminder_date = datetime.strptime(reminder['date'], '%Y-%m-%d').date()
                if reminder_date == now.date() and reminder_time <= now.time():
                    is_due = True
            
            elif reminder['type'] == 'monthly':
                if reminder['day_of_month'] == now.day and reminder_time <= now.time():
                    is_due = True
            
            if is_due:
                print(f"Sending reminder for: {reminder['description']}")
                
                # Construct the full message with the "done" link
                unique_id = reminder['id']
                done_link = f"{WEB_APP_URL}/complete/{unique_id}"
                full_message = f"🔔 REMINDER: {reminder['message']} {done_link}"
                
                send_whatsapp_message(reminder['recipient'], full_message)
                
                # Mark as 'done' so it doesn't send again today
                reminder['status'] = 'done'
                something_changed = True

    if something_changed:
        save_reminders(reminders)
    else:
        print(f"Checked at {now.strftime('%H:%M:%S')}. No reminders due.")

if __name__ == "__main__":
    check_and_send_reminders()