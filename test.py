import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

chrome_options = Options()
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--start-maximized')

chrome_driver = "/usr/local/bin/chromedriver"
service = Service(chrome_driver)
browser = webdriver.Chrome(service=service, options=chrome_options)

browser.get("https://www.perplexity.ai/account/api")

wait = WebDriverWait(browser, 20)



time.sleep(15)  

browser.quit()












# import time
# import random
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# import json


# chrome_options = Options()
# chrome_options.add_argument('--disable-gpu')
# chrome_options.add_argument('--start-maximized')
# chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
# chrome_options.add_experimental_option('useAutomationExtension', False)
# chrome_options.add_argument('--disable-blink-features=AutomationControlled')



# chrome_driver = "/usr/local/bin/chromedriver"
# service = Service(chrome_driver)
# browser = webdriver.Chrome(service=service, options=chrome_options)


# browser.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
#     'source': '''
#         Object.defineProperty(navigator, 'webdriver', {
#             get: () => undefined
#         })
#     '''
# })

# # Read questions from file
# def read_questions(filename):
#     with open(filename, 'r', encoding='utf-8') as file:
#         questions = [line.strip() for line in file if line.strip()]
#     return questions


# def human_type(element, text):
#     element.click()
#     element.send_keys(Keys.CONTROL + "a")
#     element.send_keys(Keys.BACKSPACE)
    
#     # Type with random delays between characters
#     for character in text:
#         element.send_keys(character)
#         time.sleep(random.uniform(0.05, 0.2))  

# def wait_for_response_completion():
#     try:
#         # Wait for the "Stop generating" button to appear (indicating response is being generated)
#         WebDriverWait(browser, 30).until(
#             EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='stop-generating-response-button']"))
#         )
#         print("Response generation started...")
        
#         # Now wait for the "Stop generating" button to disappear (indicating response is complete)
#         WebDriverWait(browser, 120).until(
#             EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-testid='stop-generating-response-button']"))
#         )
#         print("Response generation completed.")
        
#         # Additional short wait to ensure everything is fully loaded
#         time.sleep(random.uniform(1, 3))
#         return True
        
#     except Exception as e:
#         print(f"Error waiting for response: {str(e)}")
#         return False


# def ask_question(question):
#     try:
#         # Wait for the input field to be present and interactable
#         input_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[id='ask-input'][contenteditable='true']")))
        
#         # Type the question in a human-like way
#         human_type(input_field, question)
        
#         # Add a small random delay before clicking submit
#         time.sleep(random.uniform(0.5, 1.5))
        
#         # Find and click the submit button
#         submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='submit-button']")))
#         submit_button.click()
        
#         # Wait for the response to complete
#         if wait_for_response_completion():
           
#             response_containers = browser.find_elements(By.CSS_SELECTOR, ".prose")
#             if response_containers:
#                 # Get the most recent response (last one in the list)
#                 response = response_containers[-1].text
#                 return response
#             else:
#                 return "No response found. The page structure might have changed."
#         else:
#             return "Failed to get complete response."
            
#     except Exception as e:
#         return f"Error processing question: {str(e)}"


# try:
#     # Navigate to Perplexity AI
#     browser.get("https://www.perplexity.ai/")
    
#     # Wait for the page to load
#     wait = WebDriverWait(browser, 20)
    
#     # Wait for initial page elements to load with random delay
#     time.sleep(random.uniform(3, 6))
    
#     questions = read_questions('questions.txt')
#     results = []
    
#     print(f"Found {len(questions)} questions to process")
    
#     # Process each question
#     for i, question in enumerate(questions, 1):
#         print(f"Processing question {i}/{len(questions)}: {question}")
        
#         response = ask_question(question)
#         results.append({
#             "question": question,
#             "response": response
#         })
        
#         print(f"Response received for question {i}")
#         print("-" * 50)
        
#         # Add a random delay between questions (like a human would)
#         delay = random.uniform(5, 15)
#         print(f"Waiting {delay:.1f} seconds before next question...")
#         time.sleep(delay)
    
#     with open('responses.json', 'w', encoding='utf-8') as f:
#         json.dump(results, f, indent=2, ensure_ascii=False)
    
#     print("All questions processed. Results saved to responses.json")
    
# except Exception as e:
#     print(f"An error occurred: {str(e)}")
    
# finally:
#     browser.quit()
