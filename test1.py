import time
import random
import json
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# ------------------- Human typing function ------------------- #
def human_type(element, text):
    element.click()
    element.send_keys(Keys.CONTROL + "a")
    element.send_keys(Keys.BACKSPACE)
    for character in text:
        element.send_keys(character)
        time.sleep(random.uniform(0.05, 0.18))

# ------------------- Read questions ------------------- #
def read_questions(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        questions = [line.strip() for line in file if line.strip()]
    return questions

# ------------------- Wait for response ------------------- #
def wait_for_response_completion(browser):
    try:
        print("Waiting for response to start...")
        # Wait for response container
        WebDriverWait(browser, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".prose, [class*='answer'], [class*='response']"))
        )
        print("Response generation completed.")
        time.sleep(2)  # small buffer
        return True
    except Exception as e:
        print(f"Error waiting for response: {e}")
        return True

# ------------------- Ask question ------------------- #
def ask_question(browser, wait, question):
    try:
        input_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[id='ask-input'][contenteditable='true']")))
        human_type(input_field, question)
        time.sleep(random.uniform(0.5, 1.5))
        
        submit_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='submit-button'], button[type='submit']"))
        )
        submit_button.click()

        if wait_for_response_completion(browser):
            selectors = [".prose", "[class*='answer']", "[class*='response']", "[class*='message']", ".text-gray-800"]
            response = ""
            for selector in selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        response = elements[-1].text
                        if response and len(response) > 50:
                            break
                except:
                    continue
            return response if response else "No response found. Page structure might have changed."
        else:
            return "Failed to get complete response."
    except Exception as e:
        return f"Error processing question: {e}"

# ------------------- Main script ------------------- #
try:
    # Use undetected Chrome
    options = uc.ChromeOptions()
    options.add_argument('--start-maximized')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-blink-features=AutomationControlled')

    browser = uc.Chrome(options=options)
    wait = WebDriverWait(browser, 20)

    browser.get("https://www.perplexity.ai/")
    time.sleep(random.uniform(3, 6))

    # Accept cookies if present
    try:
        cookie_button = browser.find_element(By.XPATH, "//button[contains(text(),'Accept') or contains(text(),'Agree')]")
        cookie_button.click()
        time.sleep(1)
    except:
        pass

    questions = read_questions('questions.txt')
    results = []

    print(f"Found {len(questions)} questions")

    for i, question in enumerate(questions, 1):
        print(f"Processing question {i}/{len(questions)}: {question}")
        response = ask_question(browser, wait, question)
        results.append({"question": question, "response": response})
        print(f"Response length: {len(response)}")
        delay = random.uniform(5, 15)
        print(f"Waiting {delay:.1f}s before next question...\n{'-'*50}")
        time.sleep(delay)

    with open('responses.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("All questions processed. Results saved to responses.json")

except Exception as e:
    print(f"Error: {e}")

finally:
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
#         # time.sleep(random.uniform(0.05, 0.01))
#         time.sleep(random.uniform(0.05, 0.18))
  

# def wait_for_response_completion():
#     try:
#         # Wait for the response to start generating
#         print("Waiting for response to start...")
        
#         # Try multiple approaches to detect response completion
#         # 1. Wait for the thinking indicator to appear then disappear
#         try:
#             WebDriverWait(browser, 10).until(
#                 EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='thinking'], [class*='loading'], [class*='generate']"))
#             )
#             print("Response generation started...")
#         except:
#             print("No thinking indicator found, continuing...")
        
#         # 2. Wait for the response container to be populated
#         WebDriverWait(browser, 30).until(
#             EC.presence_of_element_located((By.CSS_SELECTOR, ".prose, [class*='answer'], [class*='response']"))
#         )
        
#         # 3. Wait for content to stabilize (no new elements being added)
#         print("Waiting for response to complete...")
#         time.sleep(5) 
        
#         # 4. Check if we can find the input field again (indicates response is done)
#         WebDriverWait(browser, 30).until(
#             EC.element_to_be_clickable((By.CSS_SELECTOR, "[id='ask-input'][contenteditable='true']"))
#         )
        
#         print("Response generation completed.")
#         return True
        
#     except Exception as e:
#         print(f"Error waiting for response: {str(e)}")
#         # Even if we get an error, we might still have a response
#         return True


# def ask_question(question):
#     try:
#         # Wait for the input field to be present and interactable
#         input_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[id='ask-input'][contenteditable='true']")))
        
#         # Type the question in a human-like way
#         human_type(input_field, question)
        
#         time.sleep(random.uniform(0.5, 1.5))
        
#         # Find and click the submit button
#         submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='submit-button'], button[type='submit']")))
#         submit_button.click()
        
#         # Wait for the response to complete
#         if wait_for_response_completion():
#             # Try multiple selectors to find the response
#             selectors = [
#                 ".prose",
#                 "[class*='answer']",
#                 "[class*='response']",
#                 "[class*='message']",
#                 ".text-gray-800"
#             ]
            
#             response = ""
#             for selector in selectors:
#                 try:
#                     response_containers = browser.find_elements(By.CSS_SELECTOR, selector)
#                     if response_containers:
#                         # Get the most recent response (last one in the list)
#                         response = response_containers[-1].text
#                         if response and len(response) > 50:  
#                             break
#                 except:
#                     continue
            
#             if response:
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
    
#     try:
#         cookie_button = browser.find_element(By.CSS_SELECTOR, "button:contains('Accept'), button:contains('Agree')")
#         cookie_button.click()
#         time.sleep(1)
#     except:
#         pass
    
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
#         print(f"Response length: {len(response)} characters")
#         print("-" * 50)
        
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