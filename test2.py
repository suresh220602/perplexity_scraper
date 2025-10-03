import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def human_type(element, text, delay_range=(0.9, 0.19)):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))  

# --- Selenium setup ---
chrome_options = Options()
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--start-maximized')

chrome_driver = "/usr/local/bin/chromedriver"
service = Service(chrome_driver)
browser = webdriver.Chrome(service=service, options=chrome_options)

browser.get("https://www.perplexity.ai/account/api")

wait = WebDriverWait(browser, 20)

# --- Wait for email input field ---
email_input = wait.until(
    EC.presence_of_element_located((By.NAME, "email"))
)

# human_type(email_input, "sureshkumar.d@redrubytechnologies.com")
human_type(email_input, "webscraping2002@gmail.com")


time.sleep(50)  
browser.quit()















# import time
# import random
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC




# # --- Selenium setup ---
# chrome_options = Options()
# chrome_options.add_argument('--disable-gpu')
# chrome_options.add_argument('--start-maximized')

# chrome_driver = "/usr/local/bin/chromedriver"
# service = Service(chrome_driver)
# browser = webdriver.Chrome(service=service, options=chrome_options)

# browser.get("https://www.perplexity.ai/account/api")

# wait = WebDriverWait(browser, 20)

# try:
#     # Wait for the Close button to be clickable and click it
#     close_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//div[text()='Close']]")))
#     close_button.click()
#     print("Close button clicked successfully!")
    
# except Exception as e:
#     print(f"Error clicking Close button: {e}")

# time.sleep(50)  
# browser.quit()



























# import time
# import random
# import undetected_chromedriver as uc
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC


# def human_type(element, text, delay_range=(0.05, 0.15)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# browser = None

# try:
#     browser = uc.Chrome(
#         options=None,  
#         headless=False
#     )
    
#     browser.get("https://www.perplexity.ai/account/api")

#     wait = WebDriverWait(browser, 30)

#     email_input = wait.until(
#         EC.presence_of_element_located((By.NAME, "email"))
#     )

#     human_type(email_input, "sureshkumar.d@redrubytechnologies.com")
#     # human_type(email_input, "webscraping2002@gmail.com")

    
#     print("Email entered. Clicking continue button...")
    
#     continue_button = wait.until(
#         EC.element_to_be_clickable((By.XPATH, "//button[.//div[contains(text(), 'Continue with email')]]"))
#     )
    
#     time.sleep(1)
#     continue_button.click()
    
#     print("Continue button clicked. Waiting for next step...")
    
#     time.sleep(60)  

    
# except Exception as e:
#     print(f"An error occurred: {e}")
    
# finally:
#     if browser:
#         browser.quit()