import time
import random
import re
import os
import subprocess
import signal
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from pymongo import MongoClient
from datetime import datetime
import pyperclip



class TorBrowserAutomation:
    def __init__(self):
        self.tor_process = None
        self.browser = None
        
    def start_tor_browser_automatically(self):
        print("🚀 Starting Tor Browser automatically...")
        
        # Use tor binary directly instead of the full browser
        tor_binary_path = "/home/ubuntu24/Music/tor-browser/tor-browser/Browser/TorBrowser/Tor/tor"
        
        if not os.path.exists(tor_binary_path):
            print("❌ Tor binary not found, trying alternative approach...")
            return self.start_tor_proxy_only()
        
        try:
            # Start Tor proxy only (not the full browser)
            self.tor_process = subprocess.Popen(
                [tor_binary_path, "--defaults-torrc"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid,
                cwd="/home/ubuntu24/Music/tor-browser/tor-browser/Browser/TorBrowser/Tor/"
            )
            print("✅ Tor proxy process started")
            
            # Wait for Tor to initialize
            print("⏳ Waiting for Tor proxy connection...")
            
            # Check Tor connection
            for i in range(12):
                if self.check_tor_connection():
                    print("✅ Tor proxy is connected and ready!")
                    return True
                print(f"⏰ Waiting for Tor proxy... ({i*5 + 5}/60 seconds)")
                time.sleep(5)
            
            print("⚠️ Tor proxy connection slow, continuing anyway...")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start Tor proxy: {e}")
            return self.start_tor_proxy_only()

    
    
    def start_tor_proxy_only(self):
        print("🔄 Trying alternative Tor connection method...")
        try:
            # Try to use system tor if available
            self.tor_process = subprocess.Popen(
                ["tor", "--quiet"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
            print("✅ System Tor started")
            time.sleep(10)
            return True
        except:
            print("❌ Could not start Tor proxy")
            return False



    def check_tor_connection(self):
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            
            result1 = sock.connect_ex(('127.0.0.1', 9050))  # Standard Tor port
            result2 = sock.connect_ex(('127.0.0.1', 9150))  # Tor Browser port
            sock.close()
            
            return result1 == 0 or result2 == 0
            
        except:
            return False



    def setup_tor_browser(self):
        firefox_options = Options()
        
        # firefox_options.add_argument("--headless")
        
        tor_binary = "/home/ubuntu24/Music/tor-browser/tor-browser/Browser/firefox"
        firefox_options.binary_location = tor_binary
        
        # Tor proxy settings - use standard Tor port
        firefox_options.set_preference("network.proxy.type", 1)
        firefox_options.set_preference("network.proxy.socks", "127.0.0.1")
        firefox_options.set_preference("network.proxy.socks_port", 9050)  
        firefox_options.set_preference("network.proxy.socks_remote_dns", True)
        firefox_options.set_preference("network.proxy.socks_version", 5)
        
        # Enhanced privacy settings
        firefox_options.set_preference("places.history.enabled", False)
        firefox_options.set_preference("privacy.clearOnShutdown.offlineApps", True)
        firefox_options.set_preference("privacy.clearOnShutdown.passwords", True)
        firefox_options.set_preference("privacy.clearOnShutdown.siteSettings", True)
        firefox_options.set_preference("privacy.sanitize.sanitizeOnShutdown", True)
        firefox_options.set_preference("signon.rememberSignons", False)
        
        # Performance settings
        firefox_options.set_preference("dom.ipc.processCount", 1)
        firefox_options.set_preference("javascript.enabled", True)
        
        # Disable automation flags detection
        firefox_options.set_preference("dom.webdriver.enabled", False)
        firefox_options.set_preference("useAutomationExtension", False)
        firefox_options.add_argument("--disable-blink-features=AutomationControlled")
        
        # Set user agent to look like normal browser
        firefox_options.set_preference("general.useragent.override", "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0")
        
        # Window size for visible browser
        firefox_options.add_argument("--width=1200")
        firefox_options.add_argument("--height=800")
        
        # firefox_options.set_preference("permissions.default.image", 2)
        
        # GeckoDriver path
        geckodriver_path = "/usr/local/bin/geckodriver"
        service = Service(geckodriver_path)
        
        try:
            self.browser = webdriver.Firefox(service=service, options=firefox_options)
            self.browser.set_page_load_timeout(45)
            print("✅ Firefox with Tor proxy configured (VISIBLE MODE)")
            return WebDriverWait(self.browser, 45)
        except Exception as e:
            print(f"❌ Failed to start browser: {e}")
            raise

    
    
    def verify_tor_connection(self):
        print("🔍 Verifying Tor connection...")
        
        try:
            self.browser.get("https://check.torproject.org")
            time.sleep(8)
            
            page_content = self.browser.page_source
            
            if "Congratulations" in page_content:
                print("✅ Tor connection verified successfully!")
                return True
            else:
                # Try alternative check
                self.browser.get("https://ipinfo.io")
                time.sleep(5)
                ip_content = self.browser.page_source
                if "tor" in ip_content.lower():
                    print("✅ Tor connection verified via IP check!")
                    return True
                else:
                    print("⚠️ Tor check inconclusive, continuing anyway...")
                    return True
                
        except Exception as e:
            print(f"⚠️ Tor verification failed: {e}, continuing...")
            return True

    
    
    def cleanup(self):
        print("🧹 Cleaning up processes...")
        
        if self.browser:
            try:
                self.browser.quit()
                print("✅ Browser closed")
            except Exception as e:
                print(f"⚠️ Error closing browser: {e}")
        
        if self.tor_process:
            try:
                os.killpg(os.getpgid(self.tor_process.pid), signal.SIGTERM)
                print("✅ Tor process terminated")
            except Exception as e:
                print(f"⚠️ Error terminating Tor: {e}")
        
        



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



def human_like_typing(element, text):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.05, 0.15))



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



def wait_for_response_completion(browser, wait, timeout=180):
    start_time = time.time()
    last_text = ""
    stable_count = 0
    required_stable_checks = 2  
    
    print("⏳ Waiting for response to complete...")
    
    while time.time() - start_time < timeout:
        try:
            # Check for stop button or loading indicators
            stop_selectors = [
                "button[aria-label*='Stop']",
                "button[aria-label*='stop']",
                "[data-testid*='stop']",
                ".loading",
                "[class*='loading']"
            ]
            
            loading_detected = False
            for selector in stop_selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            loading_detected = True
                            break
                except:
                    continue
            
            if loading_detected:
                print("🔄 Response still generating...")
                stable_count = 0
                time.sleep(4)
                continue
            
            # Get current response text
            current_text = extract_perplexity_response_text(browser)
            
            if not current_text or len(current_text) < 50:
                time.sleep(4)
                continue
            
            # Check if text has stabilized
            if current_text == last_text:
                stable_count += 1
                print(f"✅ Response stable for {stable_count}/{required_stable_checks} checks")
            else:
                stable_count = 0
                last_text = current_text
                print(f"📄 Response updating... current length: {len(current_text)} characters")
            
            # Complete if text is stable
            if stable_count >= required_stable_checks:
                print("🎯 Response complete!")
                return current_text
                
            if not loading_detected and len(current_text) > 100 and stable_count >= 1:
                print("🎯 Response complete (no loading indicators + text stable)!")
                return current_text
                
        except StaleElementReferenceException:
            continue
        except Exception as e:
            print(f"⚠️ Error checking response: {e}")
        
        time.sleep(4)
    
    print("⏰ Timeout reached, returning current text")
    return last_text if last_text else "No response received or timeout"



def extract_perplexity_response_text(browser):
    try:
        # Multiple strategies to find Perplexity response
        selectors = [
            "[data-testid='search-answer']",
            ".prose",
            "[class*='message']",
            "[class*='answer']",
            "[class*='response']",
            ".min-h-\\[60vh\\]", 
        ]
        
        for selector in selectors:
            try:
                elements = browser.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    # Get the last (most recent) element
                    latest_element = elements[-1]
                    text = latest_element.text.strip()
                    
                    if text and len(text) > 100:
                        return text
            except:
                continue
        
        # Fallback: look for any substantial text blocks
        try:
            body_text = browser.find_element(By.TAG_NAME, "body").text
            lines = [line.strip() for line in body_text.split('\n') if line.strip()]
            
            # Find response-like content (long paragraphs)
            response_lines = []
            for line in lines:
                if (len(line) > 80 and 
                    not line.startswith('©') and
                    not 'perplexity' in line.lower() and
                    not 'search' in line.lower() and
                    not line.endswith('?')):
                    response_lines.append(line)
            
            if response_lines:
                return '\n'.join(response_lines[-5:])  
        except:
            pass
        
        return ""
        
    except Exception as e:
        print(f"Error extracting Perplexity response: {e}")
        return ""



def find_perplexity_input_field(wait):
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
            print(f"✅ Found Perplexity input field: {selector}")
            return element
        except:
            continue
    raise Exception("❌ Could not find Perplexity input field")



def find_perplexity_submit_button(wait):
    selectors = [
        "button[aria-label*='Submit']",
        "button[aria-label*='submit']", 
        "[data-testid='submit-button']",
        "button[type='submit']",
        "button[aria-label*='search']",
        "button[aria-label*='send']",
        "button:has(svg)"
    ]
    
    for selector in selectors:
        try:
            button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
            print(f"✅ Found Perplexity submit button: {selector}")
            return button
        except:
            continue
    return None



def close_perplexity_popups(browser):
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



def navigate_perplexity_new_chat(browser, wait):
    try:
        print("🔄 Starting new Perplexity chat...")
        
        # Try to find and click "New Thread" or similar button
        new_chat_selectors = [
            "button[aria-label*='New']",
            "button[title*='New']",
            "[data-testid*='new']",
            "a[href*='new']"
        ]
        
        for selector in new_chat_selectors:
            try:
                buttons = browser.find_elements(By.CSS_SELECTOR, selector)
                for button in buttons:
                    if button.is_displayed():
                        button.click()
                        print("✅ Clicked new chat button")
                        time.sleep(3)
                        return True
            except:
                continue
        
        # Fallback: reload the page
        print("🔄 Reloading page for fresh context...")
        browser.refresh()
        time.sleep(5)
        close_perplexity_popups(browser)
        return True
        
    except Exception as e:
        print(f"Error starting new chat: {e}")
        return False



def scrape_perplexity_responses(questions, perplexity_id):
    tor_automation = TorBrowserAutomation()
    
    try:
        # Step 1: Start Tor proxy automatically
        print("=" * 60)
        print("🤖 STARTING TOR SCRAPING FOR PERPLEXITY (VISIBLE MODE)")
        print("=" * 60)
        
        if not tor_automation.start_tor_browser_automatically():
            print("❌ Failed to start Tor proxy")
            return False
        
        # Step 2: Setup browser in VISIBLE mode
        print("🚀 Setting up browser automation (VISIBLE MODE)...")
        wait = tor_automation.setup_tor_browser()
        browser = tor_automation.browser
        
        # Step 3: Verify connection
        tor_automation.verify_tor_connection()
        
        # Step 4: Navigate to Perplexity
        print("🌐 Navigating to Perplexity AI...")
        browser.get("https://www.perplexity.ai")
        time.sleep(10)
        
        # Handle initial popups
        close_perplexity_popups(browser)
        
        # Step 5: Process all questions
        for idx, question_data in enumerate(questions, start=1):
            question_id = question_data['id']
            question_text = question_data['text']
            
            print(f"\n{'='*50}")
            print(f"[*] Asking Q{idx}: {question_text[:50]}...")
            print(f"{'='*50}")
            
            try:
                # Start new chat for each question (except first)
                if idx > 1:
                    navigate_perplexity_new_chat(browser, wait)
                    time.sleep(5)
                
                # Enhance question
                enhanced_question = f"{question_text} Please provide detailed citations and sources for your information with proper links."
                
                print(f"[{idx}] Waiting for Perplexity input box...")
                input_box = find_perplexity_input_field(wait)
                
                # Clear and type
                input_box.click()
                time.sleep(2)
                
                # Clear using multiple methods
                input_box.send_keys(Keys.CONTROL + 'a')
                input_box.send_keys(Keys.DELETE)
                time.sleep(1)
                
                print(f"[{idx}] Typing question...")
                human_like_typing(input_box, enhanced_question)
                time.sleep(2)
                
                # Send question
                print(f"[{idx}] Sending question...")
                submit_btn = find_perplexity_submit_button(wait)
                
                if submit_btn:
                    submit_btn.click()
                    print("✅ Question submitted via button")
                else:
                    input_box.send_keys(Keys.ENTER)
                    print("✅ Question submitted via Enter")
                
                print(f"[{idx}] Waiting for response...")
                answer = wait_for_response_completion(browser, wait)
                
                print(f"[+] Got response for Q{idx} ({len(answer)} chars)")
                
                # Extract links
                links = extract_links(answer)
                print(f"[+] Found {len(links)} links")
                
                # Save to MongoDB
                response_id = save_response_to_mongodb(question_id, answer, perplexity_id)
                print(f"💾 Saved to MongoDB with ID: {response_id}")
                
                # Wait between questions
                wait_time = random.uniform(12, 20)
                print(f"⏳ Waiting {wait_time:.1f}s...")
                time.sleep(wait_time)
                
            except Exception as e:
                print(f"❌ Error with question {idx}: {e}")
                save_response_to_mongodb(question_id, f"ERROR - {e}", perplexity_id)
                
                if idx < len(questions):
                    print("🔄 Recovery via refresh...")
                    browser.refresh()
                    time.sleep(10)
                
        print("✅ ALL PERPLEXITY QUESTIONS COMPLETED!")
        return True
        
    except Exception as e:
        print(f"❌ System error: {e}")
        return False
    finally:
        # Clean up
        tor_automation.cleanup()



def main():
    print("🤖 STARTING TOR SCRAPING SYSTEM FOR PERPLEXITY")
    print("This script will:")
    print("1. Start Tor proxy")
    print("2. Connect to Tor network") 
    print("3. Navigate to Perplexity using Firefox (VISIBLE)")
    print("4. Ask all questions from MongoDB")
    print("5. Save all responses to MongoDB")
    print("6. Clean up everything automatically")
    print("-" * 60)
    
    # Setup MongoDB
    questions, perplexity_id = setup_mongodb()
    
    if not questions or not perplexity_id:
        print("❌ Setup failed: No questions or Perplexity ID")
        return
    
    print(f"📊 Found {len(questions)} questions to process")
    
    # Run scraping
    success = scrape_perplexity_responses(questions, perplexity_id)
    
    if success:
        print("🎉 TOR SCRAPING FOR PERPLEXITY COMPLETED SUCCESSFULLY!")
        print("📊 All responses saved to MongoDB")
    else:
        print("💥 Tor scraping for Perplexity failed!")

if __name__ == "__main__":
    main()
































