import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys




def human_type(element, text, delay_range=(0.05, 0.2)):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

def wait_for_response(browser, wait, timeout=120):
    print("Waiting for new response to complete...")
    
    # First, wait for thinking indicator to appear (new response starting)
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator']")))
        print("Thinking indicator appeared - new response starting")
    except:
        print("No thinking indicator detected, but continuing...")
    
    # Now wait for thinking to complete and new response to appear
    try:
        # Wait for thinking indicator to disappear
        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator']")))
        print("Thinking completed")
        
        # Wait a moment for the response to start rendering
        time.sleep(3)
        
        # Find the LATEST response container
        response_selectors = [
            "[data-testid='search-answer']",
            ".prose", 
            "[class*='answer']",
            "[class*='response']",
            "[class*='result']"
        ]
        
        response_element = None
        for selector in response_selectors:
            try:
                # Get all matching elements and take the last one (most recent)
                elements = browser.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    response_element = elements[-1]  # Get the latest response
                    print(f"Found latest response container with selector: {selector}")
                    break
            except:
                continue
        
        if response_element:
            # Wait for NEW text to appear and stabilize
            last_text = ""
            stable_count = 0
            max_stable_checks = 3
            empty_checks = 0
            max_empty_checks = 5  # Allow some time for text to start appearing
            
            for i in range(timeout // 2):
                try:
                    current_text = response_element.text.strip()
                    
                    if not current_text or len(current_text) < 50:
                        empty_checks += 1
                        print(f"Waiting for response text to appear... ({empty_checks}/{max_empty_checks})")
                        if empty_checks >= max_empty_checks:
                            print("Response seems empty, moving on...")
                            return True
                    elif current_text and current_text != last_text:
                        print(f"Response generating... ({len(current_text)} characters)")
                        last_text = current_text
                        stable_count = 0
                        empty_checks = 0
                    elif current_text and current_text == last_text:
                        stable_count += 1
                        print(f"Response stable for {stable_count} check(s)")
                        
                        if stable_count >= max_stable_checks:
                            print("New response completed and stable!")
                            time.sleep(2)
                            return True
                    
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"Error checking response text: {e}")
                    time.sleep(2)
            
            print("Response timeout reached")
            return True
            
        else:
            print("No response element found, waiting fixed time...")
            time.sleep(20)
            return True
            
    except Exception as e:
        print(f"Error waiting for response: {e}")
        time.sleep(20)
        return True

def read_questions_from_file(filename="questions.txt"):
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            questions = [line.strip() for line in file if line.strip()]
        return questions
    except FileNotFoundError:
        print(f"Error: {filename} not found. Please make sure the file exists.")
        return []
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        return []

def find_input_field(wait):
    input_selectors = [
        "[id='ask-input'][contenteditable='true']",
        "[contenteditable='true'][id*='ask']",
        "[contenteditable='true']",
        "textarea[contenteditable='true']",
        ".ProseMirror",
        "[data-testid='search-input']",
        "[role='textbox']",
        "div[contenteditable='true']"
    ]
    
    for selector in input_selectors:
        try:
            element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
            print(f"Found input field with selector: {selector}")
            return element
        except:
            continue
    raise Exception("Could not find input field with any selector")

def find_submit_button(wait):
    submit_button_selectors = [
        "[data-testid='submit-button']",
        "button[type='submit']",
        "button[aria-label*='submit']",
        "button[aria-label*='search']",
        "button[aria-label*='send']",
        ".ml-2 > button",
        "button:has(svg)",
        "button[class*='submit']",
        "button[class*='search']"
    ]
    
    for selector in submit_button_selectors:
        try:
            submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
            print(f"Found submit button with selector: {selector}")
            return submit_button
        except:
            continue
    return None

def close_popups(browser, wait):
    """Close any popups that might be blocking the interface"""
    popup_selectors = [
        "//button[.//div[contains(text(), 'Close')]]",
        "//button[contains(@class, 'close')]",
        "//button[@aria-label='Close']",
        "//div[@role='dialog']//button[contains(text(), 'Close')]",
        "//button[contains(text(), 'Close')]",
        "//div[contains(@class, 'modal')]//button[contains(text(), 'Close')]"
    ]
    
    for selector in popup_selectors:
        try:
            close_buttons = browser.find_elements(By.XPATH, selector)
            for button in close_buttons:
                if button.is_displayed():
                    print(f"Found and clicking close button with selector: {selector}")
                    browser.execute_script("arguments[0].click();", button)
                    time.sleep(2)
                    print("Popup closed successfully!")
                    return True
        except Exception as e:
            continue
    
    try:
        overlay = browser.find_elements(By.CSS_SELECTOR, "div[class*='overlay'], div[class*='backdrop'], div[class*='modal']")
        for element in overlay:
            if element.is_displayed():
                browser.execute_script("arguments[0].click();", element)
                time.sleep(1)
                print("Clicked overlay to close popup")
                return True
    except:
        pass
    
    return False

def safe_click_input_field(browser, wait):
    """Safely click the input field, handling any popups that might interfere"""
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            if close_popups(browser, wait):
                time.sleep(2)
            
            input_field = find_input_field(wait)
            browser.execute_script("arguments[0].click();", input_field)
            print("Input field clicked successfully using JavaScript")
            return input_field
            
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_attempts - 1:
                time.sleep(2)
                if attempt == 1:
                    print("Refreshing page...")
                    browser.refresh()
                    time.sleep(5)
                    # After refresh, wait for page to load
                    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            else:
                raise e

def ensure_ready_for_new_question(browser, wait):
    """Ensure the page is ready for a new question"""
    print("Ensuring page is ready for new question...")
    
    # Close any popups
    close_popups(browser, wait)
    
    # Wait for submit button to be ready (indicating ready for new input)
    try:
        submit_button = find_submit_button(wait)
        if submit_button and submit_button.is_enabled():
            print("Page is ready for new question")
            return True
    except:
        pass
    
    # Additional wait
    time.sleep(3)
    return True

def main():
    questions = read_questions_from_file("questions.txt")

    if not questions:
        print("No questions found. Exiting...")
        return

    print(f"Loaded {len(questions)} questions from questions.txt")

    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-extensions")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")

    try:
        print("Initializing browser...")
        browser = uc.Chrome(options=options, use_subprocess=False)
        
        browser.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        wait = WebDriverWait(browser, 30)

        print("Navigating to Perplexity AI...")
        browser.get("https://www.perplexity.ai")
        time.sleep(random.uniform(3, 7))

        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            print("Page loaded successfully!")
            
            close_popups(browser, wait)
            time.sleep(2)
            
            for i, question in enumerate(questions, 1):
                print(f"\n--- Processing question {i}/{len(questions)} ---")
                print(f"Question: {question}")
                
                # For questions after the first, ensure we're ready
                if i > 1:
                    ensure_ready_for_new_question(browser, wait)
                    time.sleep(2)
                
                # Safely click the input field
                input_field = safe_click_input_field(browser, wait)
                
                # Clear the field
                time.sleep(random.uniform(0.5, 1.5))
                input_field.send_keys(Keys.CONTROL + 'a')
                time.sleep(random.uniform(0.2, 0.5))
                input_field.send_keys(Keys.DELETE)
                time.sleep(random.uniform(0.3, 0.7))
                
                # Type question
                print("Typing question...")
                human_type(input_field, question, delay_range=(0.03, 0.15))
                time.sleep(random.uniform(0.5, 1.5))
                
                # Find and click submit button
                submit_button = find_submit_button(wait)
                
                if submit_button:
                    time.sleep(random.uniform(0.5, 2))
                    browser.execute_script("arguments[0].click();", submit_button)
                    print("Question submitted!")
                else:
                    print("Using Enter key to submit...")
                    input_field.send_keys(Keys.ENTER)
                    print("Question submitted using Enter key!")
                
                # Wait for NEW response to complete
                wait_for_response(browser, wait)
                
                # Wait before next question (if any remaining)
                if i < len(questions):
                    next_delay = random.uniform(5, 10)
                    print(f"Waiting {next_delay:.1f} seconds before next question...")
                    time.sleep(next_delay)
                else:
                    print("All questions completed!")
            
            print(f"\nAll {len(questions)} questions processed successfully!")
            
        except Exception as e:
            print(f"Error during automation: {e}")
            browser.save_screenshot("error_screenshot.png")
            print("Screenshot saved as error_screenshot.png")

        print("Waiting 15 seconds before closing...")
        time.sleep(15)
        
    except Exception as e:
        print(f"Error initializing browser: {e}")
    finally:
        if 'browser' in locals():
            browser.quit()
            print("Browser closed.")

if __name__ == "__main__":
    main()