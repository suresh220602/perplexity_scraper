import time
import random
import undetected_chromedriver as uc
import pyperclip
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from pymongo import MongoClient
from datetime import datetime
import re
from pyvirtualdisplay import Display




def setup_mongodb():
    client = MongoClient('mongodb://localhost:27017/')  
    db = client['scraping']  
    
    # Get the Perplexity LLM ID
    llms_collection = db['llms']
    perplexity = llms_collection.find_one({"name": "Perplexity"})
    if not perplexity:
        print("❌ Perplexity not found in llms collection, creating entry...")
        perplexity = llms_collection.insert_one({
            "name": "Perplexity",
            # "created_at": datetime.now()
        })
        perplexity_id = str(perplexity.inserted_id)
    else:
        perplexity_id = str(perplexity['_id'])
    
    # Get questions from MongoDB
    prompts_collection = db['prompts']
    questions = []
    for prompt in prompts_collection.find():
        questions.append({
            'id': str(prompt['_id']),
            'text': prompt['prompt']  
        })
    
    if not questions:
        print("❌ No questions found in prompts collection")
        return None, None
    
    return questions, perplexity_id



def extract_links(text):
    url_pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w\.-]*\??[/\w\.-=&%]*'
    links = re.findall(url_pattern, text)
    return links



def save_response_to_mongodb(prompt_id, response_text, llm_id):
    client = MongoClient('mongodb://localhost:27017/')  
    db = client['scraping']
    responses_collection = db['responses']
    
    links = extract_links(response_text)
    
    # Create response document
    response_doc = {
        'scraping_datetime': datetime.now(),
        'response': response_text,
        'links': links,
        'prompt_id': prompt_id,
        'llm_id': llm_id  
    }
    
    # Insert into database
    result = responses_collection.insert_one(response_doc)
    return result.inserted_id



def create_undetected_driver():
    # Start virtual display
    display = Display(visible=0, size=(1920, 1080))
    display.start()
    
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    # Remove headless argument when using virtual display
    
    options.add_experimental_option("prefs", {
        "profile.default_content_setting_values.notifications": 2,
        "profile.default_content_settings.popups": 0,
        "profile.managed_default_content_settings.images": 2,
        "profile.default_content_setting_values.clipboard": 1,
    })
    
    driver = uc.Chrome(options=options)
    driver.display = display  
    return driver





def scrape_perplexity_responses(questions, perplexity_id):
    
    driver = create_undetected_driver()
    wait = WebDriverWait(driver, 30)
    
    def human_type(element, text, delay_range=(0.05, 0.2)):
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(*delay_range))

    def wait_for_new_response(browser, wait, previous_response_text="", timeout=60):
        print("Waiting for new response to appear and stabilize...")
        
        # Wait for initial loading indicators to appear
        time.sleep(3)
        
        # Wait for response to start appearing
        response_started = False
        for i in range(15):  
            current_text = extract_latest_response_text(browser)
            if current_text and len(current_text) > 50:
                if previous_response_text and current_text != previous_response_text:
                    response_started = True
                    print("✅ New response detected (different from previous)")
                    break
                elif not previous_response_text:  
                    response_started = True
                    print("✅ First response detected")
                    break
            time.sleep(1)
        
        if not response_started:
            print("⚠️ No new response detected, proceeding anyway...")
            time.sleep(5)
            return True
        
        # Now wait for response to stabilize
        last_text = ""
        stable_count = 0
        
        for i in range(timeout // 2):
            try:
                current_text = extract_latest_response_text(browser)
                
                if current_text and len(current_text) > 100:
                    if current_text == last_text:
                        stable_count += 1
                        print(f"✅ Response stable for {stable_count}/3 checks")
                        if stable_count >= 3:
                            print("✅ Response complete and stable!")
                            return True
                    else:
                        stable_count = 0
                        last_text = current_text
                        print(f"🔄 Response updating... ({len(current_text)} chars)")
                else:
                    print("⏳ Waiting for substantial response content...")
            
            except Exception as e:
                print(f"Error checking response: {e}")
            
            time.sleep(2)
        
        print("⏰ Response stabilization timeout, proceeding...")
        return True

    def extract_latest_response_text(browser):
        try:
            # Strategy 1: Look for conversation messages in chronological order
            message_selectors = [
                "[data-testid*='message']",
                "[class*='message']",
                "[class*='conversation'] > div",
                ".prose",
                "[data-testid='search-answer']"
            ]
            
            for selector in message_selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    if len(elements) >= 2:  
                        # Get the last element (most recent response)
                        latest_element = elements[-1]
                        text = latest_element.text.strip()
                        
                        # Verify this looks like a response (not just the question)
                        if len(text) > 200 and not text.endswith('?'):
                            return text
                except:
                    continue
            
            # Strategy 2: Look for specific response containers
            response_selectors = [
                ".prose:last-of-type",
                "[data-testid='search-answer']:last-of-type",
                "[class*='answer']:last-of-type",
                "[class*='response']:last-of-type"
            ]
            
            for selector in response_selectors:
                try:
                    element = browser.find_element(By.CSS_SELECTOR, selector)
                    text = element.text.strip()
                    if len(text) > 200:
                        return text
                except:
                    continue
            
            # Strategy 3: Get all visible text and find the answer portion
            try:
                body_text = browser.find_element(By.TAG_NAME, "body").text
                lines = [line.strip() for line in body_text.split('\n') if line.strip()]
                
                # Find lines that look like response content (longer, substantive)
                response_lines = []
                for line in lines:
                    if (len(line) > 50 and 
                        not line.endswith('?') and  # Not a question
                        not any(x in line.lower() for x in ['search', 'ask', 'share', 'related', '©', 'perplexity'])):
                        response_lines.append(line)
                
                if response_lines:
                    # Take the last portion as the most recent response
                    recent_response = '\n'.join(response_lines[-10:])  
                    if len(recent_response) > 200:
                        return recent_response
            except:
                pass
            
            return ""
            
        except Exception as e:
            print(f"Error extracting latest response: {e}")
            return ""

    
    
    def get_response_with_smart_copy(browser, wait, question, previous_response=""):
        print("Attempting to copy current response...")
        
        # Wait a moment for copy button to be ready
        time.sleep(2)
        
        # Clear clipboard first
        try:
            pyperclip.copy("")
            time.sleep(0.5)
        except:
            pass
        
        # Find and click copy button
        copy_selectors = [
            "button[aria-label='Copy']",
            "button[aria-label*='copy']",
            "button[aria-label*='Copy']",
            "[data-testid='copy-button']",
            "button[title*='copy']"
        ]
        
        copied_text = ""
        
        for selector in copy_selectors:
            try:
                buttons = browser.find_elements(By.CSS_SELECTOR, selector)
                for button in reversed(buttons):  
                    if button.is_displayed() and button.is_enabled():
                        print(f"Trying copy button: {selector}")
                        
                        # Try multiple click strategies
                        click_strategies = [
                            lambda: browser.execute_script("arguments[0].click();", button),
                            lambda: ActionChains(browser).move_to_element(button).click().perform(),
                            lambda: button.click()
                        ]
                        
                        for strategy in click_strategies:
                            try:
                                strategy()
                                time.sleep(1)
                                
                                # Check clipboard
                                clipboard_content = pyperclip.paste()
                                if (clipboard_content and 
                                    len(clipboard_content.strip()) > 100 and
                                    clipboard_content.strip() != previous_response.strip()):
                                    
                                    if is_response_for_question(clipboard_content, question):
                                        print(f"✅ Successfully copied new response ({len(clipboard_content)} chars)")
                                        return clipboard_content.strip()
                                
                            except Exception as e:
                                print(f"Copy strategy failed: {e}")
                                continue
            except:
                continue
        
        # Fallback to direct extraction
        print("🔄 Copy failed, using direct extraction...")
        return extract_latest_response_text(browser)

    
    
    def is_response_for_question(text, question):
        if not text or len(text) < 100:
            return False
        
        # Extract key terms from question
        question_words = set(question.lower().split())
        text_lower = text.lower()
        
        # Count matching keywords
        matches = sum(1 for keyword in question_words if keyword in text_lower)
        
        # Should have at least 1-2 relevant keywords
        return matches >= min(2, len(question_words))

    
    
    def clean_response_text(text):
        if not text:
            return ""
        
        return text.strip()

    
    
    def get_response_for_question(browser, wait, question, previous_response=""):
        print(f"\n📋 Getting response for: {question}")
        
        max_attempts = 3
        
        for attempt in range(max_attempts):
            print(f"Attempt {attempt + 1}/{max_attempts}")
            
            # Try smart copy first
            response = get_response_with_smart_copy(browser, wait, question, previous_response)
            
            # Verify the response
            if response and len(response) > 100:
                # Check if it's different from previous response
                if previous_response and response.strip() == previous_response.strip():
                    print("⚠️ Got same response as previous question, retrying...")
                    time.sleep(3)
                    continue
                
                # Check if it's relevant to the question
                if is_response_for_question(response, question):
                    print("✅ Response verified as relevant and unique")
                    return clean_response_text(response)
                else:
                    print("⚠️ Response doesn't seem relevant to question")
            
            # If copy failed, try direct extraction
            print("🔄 Trying direct extraction...")
            response = extract_latest_response_text(browser)
            
            if response and len(response) > 100:
                if previous_response and response.strip() != previous_response.strip():
                    if is_response_for_question(response, question):
                        print("✅ Direct extraction successful")
                        return clean_response_text(response)
            
            if attempt < max_attempts - 1:
                print(f"Retrying in 5 seconds...")
                time.sleep(5)
        
        print("❌ Could not get valid response after all attempts")
        return f"Could not extract valid response for: {question}"

    
    
    def find_input_field(wait):
        selectors = [
            "textarea[placeholder*='Ask anything']",
            "div[contenteditable='true']",
            "[id='ask-input'][contenteditable='true']",
            "[contenteditable='true']",
            ".ProseMirror",
            "[data-testid='search-input']",
            "textarea[contenteditable='true']"
        ]
        
        for selector in selectors:
            try:
                element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                print(f"✅ Found input field: {selector}")
                return element
            except:
                continue
        raise Exception("❌ Could not find input field")

    
    
    def find_submit_button(wait):
        selectors = [
            "button[aria-label*='Submit']",
            "button[aria-label*='submit']",
            "[data-testid='submit-button']",
            "button[type='submit']",
            "button[aria-label*='search']",
            "button[aria-label*='send']",
            "svg[class*='submit'] + ..",
            "button:has(svg)"
        ]
        
        for selector in selectors:
            try:
                button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                print(f"✅ Found submit button: {selector}")
                return button
            except:
                continue
        return None

    
    def close_popups(browser):
        try:
            # Try escape key first
            body = browser.find_element(By.TAG_NAME, "body")
            body.send_keys(Keys.ESCAPE)
            time.sleep(1)
            
            # Try clicking close buttons
            close_selectors = [
                "button[aria-label*='close']",
                "button[aria-label*='Close']",
                "[data-testid*='close']",
                ".modal-close",
                "button[title*='close']"
            ]
            
            for selector in close_selectors:
                try:
                    buttons = browser.find_elements(By.CSS_SELECTOR, selector)
                    for button in buttons:
                        if button.is_displayed():
                            browser.execute_script("arguments[0].click();", button)
                            print(f"✅ Closed popup: {selector}")
                            time.sleep(1)
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️ Popup handling error: {e}")

    
    
    def navigate_to_new_chat(browser):
        try:
            print("🔄 Starting new chat...")
            
            # Try to find and click "New Thread" or similar button
            new_chat_selectors = [
                "button[aria-label*='New']",
                "button[title*='New']",
                "[data-testid*='new']",
                "a[href*='new']",
                "button:contains('New')"
            ]
            
            for selector in new_chat_selectors:
                try:
                    buttons = browser.find_elements(By.CSS_SELECTOR, selector)
                    for button in buttons:
                        if button.is_displayed() and 'new' in button.text.lower():
                            button.click()
                            print("✅ Clicked new chat button")
                            time.sleep(2)
                            return True
                except:
                    continue
            
            # Fallback: reload the page
            print("🔄 Reloading page for fresh context...")
            browser.refresh()
            time.sleep(5)
            close_popups(browser)
            return True
            
        except Exception as e:
            print(f"Error starting new chat: {e}")
            return False

    
    def process_single_question(driver, question_data, question_num, total_questions, perplexity_id, previous_response=""):
        question_id = question_data['id']
        question_text = question_data['text']
        
        # Enhance the question with citation request
        enhanced_question = f"{question_text} Please provide detailed citations and sources for your information with proper links."
        
        print(f"\n{'='*60}")
        print(f"🔍 Processing question {question_num}/{total_questions}")
        print(f"Q: {question_text}")
        print(f"🚀 Enhanced: {enhanced_question}")
        print('='*60)
        
        try:
            # Start new chat for each question to avoid context mixing (except first)
            if question_num > 1:
                navigate_to_new_chat(driver)
                time.sleep(3)
                close_popups(driver)
            
            # Find input field
            input_field = find_input_field(wait)
            driver.execute_script("arguments[0].scrollIntoView();", input_field)
            time.sleep(1)
            
            # Clear field thoroughly
            input_field.click()
            time.sleep(0.5)
            
            # Clear using multiple methods
            input_field.send_keys(Keys.CONTROL + 'a')
            input_field.send_keys(Keys.DELETE)
            time.sleep(0.5)
            input_field.clear()
            time.sleep(0.5)
            
            # Type enhanced question
            print("⌨️ Typing enhanced question...")
            human_type(input_field, enhanced_question)
            time.sleep(2)
            
            # Submit question
            submit_button = find_submit_button(wait)
            if submit_button:
                submit_button.click()
                print("✅ Question submitted via button")
            else:
                input_field.send_keys(Keys.ENTER)
                print("✅ Question submitted via Enter")
            
            # Wait for new response to complete
            wait_for_new_response(driver, wait, previous_response)
            
            # Additional wait for stability
            time.sleep(3)
            
            # Get response with verification
            response = get_response_for_question(driver, wait, enhanced_question, previous_response)
            
            # Save to MongoDB
            if response and len(response) > 100:
                response_id = save_response_to_mongodb(question_id, response, perplexity_id)
                print(f"💾 Response saved to MongoDB with ID: {response_id}")
                print(f"✅ Successfully saved response ({len(response)} characters)")
                return True, response
            else:
                print("❌ Response too short or empty")
                error_response = "NO VALID RESPONSE RECEIVED"
                save_response_to_mongodb(question_id, error_response, perplexity_id)
                return False, error_response
            
        except Exception as e:
            print(f"❌ Error processing question {question_num}: {e}")
            # Save error to MongoDB
            error_response = f"ERROR PROCESSING: {str(e)}"
            save_response_to_mongodb(question_id, error_response, perplexity_id)
            return False, error_response

    
    
    
    try:
        print("🌐 Navigating to Perplexity AI...")
        driver.get("https://www.perplexity.ai")
        time.sleep(5)
        
        # Handle initial popups
        close_popups(driver)
        
        previous_response = ""
        total_questions = len(questions)
        successful_questions = 0
        
        print(f"\n🚀 Starting to process {total_questions} questions...")
        
        for i, question_data in enumerate(questions, 1):
            success, response = process_single_question(
                driver, question_data, i, total_questions, perplexity_id, previous_response
            )
            
            if success:
                successful_questions += 1
                previous_response = response  # Store for next iteration
                print(f"✅ Question {i}/{total_questions} completed successfully")
            else:
                print(f"⚠️ Question {i}/{total_questions} failed, but continuing...")
            
            # Wait before next question
            if i < total_questions:
                delay = random.uniform(8, 12)
                print(f"⏳ Waiting {delay:.1f} seconds before next question...")
                time.sleep(delay)
        
        print(f"\n🎉 Completed! {successful_questions}/{total_questions} questions processed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Browser error: {e}")
        return False
    finally:
        if driver:
            driver.quit()
            if hasattr(driver, 'display'):
                driver.display.stop()
            print("🔒 Browser and virtual display closed")




def main():
    # Setup MongoDB and get questions
    questions, perplexity_id = setup_mongodb()
    
    if not questions or not perplexity_id:
        print("❌ Failed to setup MongoDB or get questions")
        return
    
    # Scrape responses from Perplexity
    success = scrape_perplexity_responses(questions, perplexity_id)
    
    if success:
        print("🎉 Perplexity scraping completed successfully!")
    else:
        print("💥 Perplexity scraping failed!")

if __name__ == "__main__":
    main()