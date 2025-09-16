from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import urllib.parse

def send_free_whatsapp_reminder():
    """
    Sends a WhatsApp reminder using Selenium on a server.
    """
    # --- CUSTOMIZE YOUR REMINDER HERE ---

    # 1. ⚠️ Put YOUR OWN WhatsApp number here in international format.
    phone_number = "+94788838279"  # e.g., "+94771234567"

    # 2. Customize the message you want to receive.
    message = "Hello from your online server! This is your daily reminder. Have a great day! 🚀"
    
    # --- End of Customization ---

    # --- Selenium Configuration for PythonAnywhere (No need to change) ---
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run Chrome in the background
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # The user data directory is crucial for staying logged in
    chrome_options.add_argument("user-data-dir=/home/Musni/whatsapp_profile") # ⚠️ IMPORTANT

    service = Service(executable_path='/usr/bin/chromedriver')
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # URL encode the message
        encoded_message = urllib.parse.quote(message)
        
        # Construct the WhatsApp Web URL
        url = f"https://web.whatsapp.com/send?phone={phone_number}&text={encoded_message}"
        
        print("Opening WhatsApp Web...")
        driver.get(url)

        # Wait for the "Send" button to be clickable (adjust timeout if needed)
        # This is the most crucial part to ensure the page is ready
        wait = WebDriverWait(driver, 60) # Wait up to 60 seconds
        send_button_xpath = '//button[@aria-label="Send"]'
        
        send_button = wait.until(EC.element_to_be_clickable((By.XPATH, send_button_xpath)))
        
        time.sleep(2) # A small delay to ensure stability
        send_button.click()
        
        print(f"Reminder sent successfully to {phone_number}!")
        time.sleep(5) # Wait for message to be sent before closing

    except Exception as e:
        print(f"An error occurred: {e}")
        # Save a screenshot for debugging if something goes wrong
        driver.save_screenshot('whatsapp_error.png')
    finally:
        driver.quit()

# This allows the script to be run directly
if __name__ == "__main__":
    send_free_whatsapp_reminder()