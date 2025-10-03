




































































































































# import time
# import random
# import undetected_chromedriver as uc
# import pyperclip
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains

# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# def wait_for_response_complete(browser, wait, timeout=60):
#     """Wait for response to complete with better detection"""
#     print("Waiting for response to complete...")
    
#     # Wait for initial loading
#     time.sleep(5)
    
#     # Check for response stability - more thorough check
#     last_text = ""
#     stable_count = 0
#     max_wait_time = timeout
    
#     for i in range(max_wait_time // 3):
#         try:
#             # Get current response text using reliable extraction
#             current_text = extract_current_response_text(browser)
            
#             if current_text and len(current_text) > 200:  # Substantial content
#                 if current_text == last_text:
#                     stable_count += 1
#                     print(f"✅ Response stable for {stable_count}/2 checks")
#                     if stable_count >= 2:
#                         print("✅ Response complete and stable!")
#                         return True
#                 else:
#                     stable_count = 0
#                     last_text = current_text
#                     print(f"🔄 Response updating... ({len(current_text)} chars)")
#             else:
#                 print("⏳ Waiting for substantial response content...")
        
#         except Exception as e:
#             print(f"Error checking response: {e}")
        
#         time.sleep(3)
    
#     print("⏰ Response timeout reached, proceeding...")
#     return True

# def extract_current_response_text(browser):
#     """Extract only the current/latest response text"""
#     try:
#         # Selectors for the most recent response
#         selectors = [
#             ".prose:last-of-type",
#             "[data-testid='search-answer']:last-of-type",
#             "[class*='message']:last-of-type [class*='prose']",
#             "[class*='answer']:last-of-type",
#             "[class*='response']:last-of-type"
#         ]
        
#         for selector in selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     # Get the last element (most recent response)
#                     latest_element = elements[-1]
#                     text = latest_element.text.strip()
#                     if len(text) > 100:
#                         return text
#             except:
#                 continue
        
#         # Fallback: try to get all messages and take the last one
#         try:
#             messages = browser.find_elements(By.CSS_SELECTOR, "[class*='message']")
#             if messages and len(messages) > 1:  # At least 2 messages (question + answer)
#                 latest_message = messages[-1]  # Last message should be the answer
#                 text = latest_message.text.strip()
#                 if len(text) > 100:
#                     return text
#         except:
#             pass
        
#         return ""
        
#     except Exception as e:
#         print(f"Error extracting current response: {e}")
#         return ""

# def wait_for_copy_button_update(browser, wait, timeout=10):
#     """Wait for copy button to update to new response"""
#     print("Waiting for copy button to update...")
    
#     # Wait a moment for the UI to update
#     time.sleep(2)
    
#     # Check if copy button is available and seems fresh
#     copy_selectors = [
#         "button[aria-label='Copy']",
#         "button[aria-label*='copy']",
#         "[data-testid='copy-button']"
#     ]
    
#     for i in range(timeout):
#         for selector in copy_selectors:
#             try:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         # Check if button looks "fresh" (not disabled, etc.)
#                         if button.is_enabled():
#                             print("✅ Copy button is ready and updated")
#                             return button
#             except:
#                 continue
#         time.sleep(1)
    
#     print("⚠️ Copy button may not have updated")
#     return None

# def attempt_smart_copy(browser, wait, question):
#     """Smart copy that ensures we get the current response"""
#     print("Attempting smart copy of current response...")
    
#     # First, wait for the copy button to update to the new response
#     copy_button = wait_for_copy_button_update(browser, wait)
    
#     if copy_button:
#         print("Trying clipboard copy with updated button...")
        
#         # Clear clipboard
#         try:
#             pyperclip.copy("")
#             time.sleep(0.5)
#         except:
#             pass
        
#         # Try to click copy button
#         strategies = [
#             lambda: browser.execute_script("arguments[0].click();", copy_button),
#             lambda: ActionChains(browser).move_to_element(copy_button).click().perform(),
#             lambda: copy_button.click()
#         ]
        
#         for i, strategy in enumerate(strategies):
#             try:
#                 print(f"Trying copy strategy {i+1}...")
#                 strategy()
#                 time.sleep(1)  # Wait for clipboard to update
                
#                 # Check clipboard
#                 for attempt in range(3):
#                     time.sleep(0.5)
#                     try:
#                         clipboard_content = pyperclip.paste()
#                         if (clipboard_content and 
#                             len(clipboard_content.strip()) > 100 and 
#                             is_likely_current_response(clipboard_content, question)):
#                             print(f"✅ Successfully copied current response ({len(clipboard_content)} chars)")
#                             return clipboard_content.strip()
#                     except:
#                         pass
                
#             except Exception as e:
#                 print(f"Copy strategy {i+1} failed: {e}")
    
#     # If clipboard copy fails, use direct extraction
#     print("🔄 Falling back to direct text extraction...")
#     return extract_current_response_reliable(browser)

# def is_likely_current_response(text, question):
#     """Check if the copied text seems like a current response (not cached)"""
#     # Basic checks to see if this looks like a fresh response
#     if not text or len(text) < 100:
#         return False
    
#     # Check if text contains keywords from the question (indicating it's relevant)
#     question_keywords = set(question.lower().split()[:5])  # First 5 words
#     text_lower = text.lower()
    
#     matching_keywords = sum(1 for keyword in question_keywords if keyword in text_lower)
    
#     # If at least 2 keywords match, it's likely the correct response
#     return matching_keywords >= 2

# def extract_current_response_reliable(browser):
#     """Reliably extract the current response text"""
#     print("Extracting current response text directly...")
    
#     try:
#         # Strategy 1: Look for the most recent prose/content block
#         selectors = [
#             ".prose:last-of-type",
#             "[data-testid='search-answer']:last-of-type", 
#             "[class*='message']:last-of-type",
#             "[class*='answer']:last-of-type"
#         ]
        
#         for selector in selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     latest_element = elements[-1]
#                     text = latest_element.text.strip()
#                     if len(text) > 200:
#                         cleaned = clean_response_text(text, "")
#                         print(f"✅ Extracted current response ({len(cleaned)} chars)")
#                         return cleaned
#             except:
#                 continue
        
#         # Strategy 2: Get all messages and find the answer
#         try:
#             messages = browser.find_elements(By.CSS_SELECTOR, "[class*='message']")
#             if len(messages) >= 2:
#                 # Assuming last message is the answer
#                 answer_message = messages[-1]
#                 text = answer_message.text.strip()
#                 if len(text) > 200:
#                     cleaned = clean_response_text(text, "")
#                     print(f"✅ Extracted from last message ({len(cleaned)} chars)")
#                     return cleaned
#         except:
#             pass
        
#         # Strategy 3: Look for specific answer indicators
#         try:
#             # Look for content that typically appears in answers
#             body_text = browser.find_element(By.TAG_NAME, "body").text
#             lines = [line.strip() for line in body_text.split('\n') if line.strip()]
            
#             # Find the answer section (after the question)
#             answer_started = False
#             answer_lines = []
            
#             for line in lines:
#                 if len(line) > 50 and not answer_started:
#                     # Likely the start of the answer
#                     answer_started = True
                
#                 if answer_started and len(line) > 10:
#                     # Skip footer/sidebar content
#                     if not any(x in line.lower() for x in ['share', 'related', 'follow', '©', 'perplexity']):
#                         answer_lines.append(line)
                
#                 # Stop if we hit what looks like the end
#                 if answer_started and any(x in line.lower() for x in ['sources:', 'references:', 'see also']):
#                     break
            
#             if answer_lines:
#                 answer_text = '\n'.join(answer_lines[-20:])  # Take last 20 lines to avoid duplicates
#                 if len(answer_text) > 200:
#                     cleaned = clean_response_text(answer_text, "")
#                     print(f"✅ Extracted from body text ({len(cleaned)} chars)")
#                     return cleaned
                    
#         except:
#             pass
        
#         return "Could not extract current response"
        
#     except Exception as e:
#         print(f"Error in reliable extraction: {e}")
#         return f"Extraction error: {str(e)}"

# def clean_response_text(text, question):
#     """Clean and format the response text"""
#     if not text:
#         return ""
    
#     # Split into lines and clean
#     lines = [line.strip() for line in text.split('\n') if line.strip()]
    
#     # Remove duplicates while preserving order
#     seen = set()
#     clean_lines = []
    
#     for line in lines:
#         # Skip very short lines and obvious UI elements
#         if (len(line) > 10 and 
#             line not in seen and 
#             not any(x in line.lower() for x in ['share', 'related', 'follow', 'perplexity.ai', '©']) and
#             not line.startswith('[') and  # Skip citation markers like [1], [2]
#             not 'http' in line.lower()):  # Skip URLs
#             seen.add(line)
#             clean_lines.append(line)
    
#     # Join with proper formatting
#     cleaned_text = '\n'.join(clean_lines)
    
#     # Remove excessive citations if present
#     import re
#     cleaned_text = re.sub(r'\[\d+\]', '', cleaned_text)  # Remove [1], [2], etc.
#     cleaned_text = re.sub(r'\s+', ' ', cleaned_text)  # Normalize whitespace
#     cleaned_text = re.sub(r'\.\s+', '.\n\n', cleaned_text)  # Add paragraph breaks
    
#     return cleaned_text.strip()

# def get_response_for_question(browser, wait, question):
#     """Get the correct response for the current question"""
#     print(f"\n📋 Getting response for: {question}")
    
#     # Use smart copy that verifies we get the current response
#     response = attempt_smart_copy(browser, wait, question)
    
#     # Verify the response seems relevant to the question
#     if response and len(response) > 100:
#         if is_likely_current_response(response, question):
#             print("✅ Response verified as current and relevant")
#             return response
#         else:
#             print("⚠️ Copied response doesn't seem relevant, using direct extraction")
    
#     # Fallback to direct extraction
#     print("🔄 Using direct text extraction as fallback...")
#     response = extract_current_response_reliable(browser)
    
#     return response

# def save_qa_pair(question, answer, question_number, filename="answers.txt"):
#     """Save question and answer pair with clear formatting"""
#     try:
#         with open(filename, 'a', encoding='utf-8') as f:
#             f.write(f"QUESTION {question_number}: {question}\n")
#             f.write("ANSWER:\n")
#             f.write(f"{answer}\n")
#             f.write("=" * 80 + "\n\n")
#         print(f"✅ Saved Q&A pair {question_number} to {filename}")
#         return True
#     except Exception as e:
#         print(f"❌ Error saving to file: {e}")
#         return False

# def find_input_field(wait):
#     """Find the input field"""
#     selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#         "textarea[contenteditable='true']"
#     ]
    
#     for selector in selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found input field: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("❌ Could not find input field")

# def find_submit_button(wait):
#     """Find the submit button"""
#     selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#         "button[aria-label*='send']"
#     ]
    
#     for selector in selectors:
#         try:
#             button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found submit button: {selector}")
#             return button
#         except:
#             continue
#     return None

# def close_popups(browser):
#     """Close any popups"""
#     try:
#         # Try escape key
#         body = browser.find_element(By.TAG_NAME, "body")
#         body.send_keys(Keys.ESCAPE)
#         time.sleep(1)
        
#         # Try close buttons
#         close_selectors = [
#             "button[aria-label*='close']",
#             "[data-testid*='close']",
#             ".modal-close",
#             "button:contains('×')"
#         ]
        
#         for selector in close_selectors:
#             try:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         browser.execute_script("arguments[0].click();", button)
#                         print(f"✅ Closed popup: {selector}")
#                         time.sleep(1)
#             except:
#                 continue
                
#     except Exception as e:
#         print(f"⚠️ Popup handling error: {e}")

# def read_questions_from_file(filename="questions.txt"):
#     """Read questions from file"""
#     try:
#         with open(filename, 'r', encoding='utf-8') as f:
#             questions = [line.strip() for line in f if line.strip()]
#         return questions
#     except Exception as e:
#         print(f"❌ Error reading {filename}: {e}")
#         return []

# def main():
#     questions = read_questions_from_file("questions.txt")
    
#     if not questions:
#         print("❌ No questions found in questions.txt")
#         return
    
#     print(f"✅ Loaded {len(questions)} questions")
    
#     # Clear answers file
#     try:
#         open("answers.txt", 'w').close()
#         print("✅ Cleared answers.txt")
#     except:
#         print("⚠️ Could not clear answers.txt")
    
#     # Setup browser
#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
    
    
#     options.add_argument("--enable-clipboard-api")
#     options.add_experimental_option("prefs", {
#         "profile.default_content_setting_values.notifications": 2,
#         "profile.default_content_settings.popups": 0,
#         "profile.managed_default_content_settings.images": 2,
#         "profile.default_content_setting_values.clipboard": 1,
#     })
    
#     try:
#         browser = uc.Chrome(options=options)
#         wait = WebDriverWait(browser, 25)  
        
#         print("🌐 Navigating to Perplexity AI...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(5)
        
#         # Handle initial popups
#         close_popups(browser)
        
#         for i, question in enumerate(questions, 1):
#             print(f"\n{'='*60}")
#             print(f"🔍 Processing question {i}/{len(questions)}")
#             print(f"Q: {question}")
#             print('='*60)
            
#             # Close popups between questions
#             if i > 1:
#                 close_popups(browser)
#                 time.sleep(2)
            
#             try:
#                 # Find input field
#                 input_field = find_input_field(wait)
#                 browser.execute_script("arguments[0].scrollIntoView();", input_field)
#                 time.sleep(1)
                
#                 # Clear field thoroughly
#                 input_field.click()
#                 time.sleep(0.5)
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(0.5)
                
#                 # Type question
#                 print("⌨️ Typing question...")
#                 human_type(input_field, question)
#                 time.sleep(1)
                
#                 # Submit question
#                 submit_button = find_submit_button(wait)
#                 if submit_button:
#                     submit_button.click()
#                     print("✅ Question submitted via button")
#                 else:
#                     input_field.send_keys(Keys.ENTER)
#                     print("✅ Question submitted via Enter")
                
#                 # Wait for response to be complete
#                 wait_for_response_complete(browser, wait)
                
#                 # Additional wait to ensure everything is settled
#                 time.sleep(2)
                
#                 # Get response with verification
#                 response = get_response_for_question(browser, wait, question)
                
#                 # Save to file
#                 if response and len(response) > 100:
#                     save_qa_pair(question, response, i)
#                     print(f"✅ Successfully saved response ({len(response)} characters)")
#                 else:
#                     print("❌ Response too short or empty")
#                     save_qa_pair(question, "NO VALID RESPONSE RECEIVED", i)
                
#                 # Wait before next question
#                 if i < len(questions):
#                     delay = random.uniform(10, 15)  # Slightly longer delay
#                     print(f"⏳ Waiting {delay:.1f} seconds before next question...")
#                     time.sleep(delay)
                    
#             except Exception as e:
#                 print(f"❌ Error processing question {i}: {e}")
#                 save_qa_pair(question, f"ERROR PROCESSING: {str(e)}", i)
#                 continue
        
#         print(f"\n🎉 All {len(questions)} questions processed successfully!")
#         print("📁 Check answers.txt for the results")
        
#     except Exception as e:
#         print(f"❌ Browser error: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("🔒 Browser closed")

# if __name__ == "__main__":
#     main()






































# import time
# import random
# import undetected_chromedriver as uc
# import pyperclip
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains

# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# def wait_for_response_complete(browser, wait, timeout=60):
#     """Wait for response to complete"""
#     print("Waiting for response to complete...")
    
#     # Wait for initial loading
#     time.sleep(3)
    
#     # Check for response stability
#     last_length = 0
#     stable_count = 0
    
#     for i in range(timeout // 3):
#         try:
#             # Look for response content
#             response_selectors = [
#                 ".prose",
#                 "[data-testid='search-answer']",
#                 "[class*='message']",
#                 "[class*='answer']"
#             ]
            
#             current_length = 0
#             for selector in response_selectors:
#                 try:
#                     elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                     for element in elements:
#                         text = element.text
#                         if text and len(text) > 100:
#                             current_length = len(text)
#                             break
#                 except:
#                     continue
#                 if current_length > 0:
#                     break
            
#             if current_length > 100:
#                 if abs(current_length - last_length) < 50:
#                     stable_count += 1
#                     if stable_count >= 2:
#                         print("✅ Response stable and complete")
#                         return True
#                 else:
#                     stable_count = 0
#                     last_length = current_length
#                     print(f"Response updating... ({current_length} chars)")
        
#         except Exception as e:
#             print(f"Error checking response: {e}")
        
#         time.sleep(3)
    
#     print("⏰ Response timeout, proceeding...")
#     return True

# def extract_response_text_reliable(browser, question):
#     """Extract response text reliably with proper formatting"""
#     print("Extracting response text...")
    
#     try:
#         # Try multiple selectors for the response content
#         selectors = [
#             ".prose",
#             "[data-testid='search-answer']",
#             "[class*='message']:last-of-type",
#             "[class*='answer']",
#             "[class*='response']"
#         ]
        
#         best_text = ""
#         best_length = 0
        
#         for selector in selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for element in elements:
#                     text = element.text.strip()
#                     if len(text) > best_length and len(text) > 100:
#                         best_text = text
#                         best_length = len(text)
#                         print(f"✅ Found response with {len(text)} characters using selector: {selector}")
#             except Exception as e:
#                 continue
        
#         if best_text:
#             # Clean and format the text
#             cleaned_text = clean_response_text(best_text, question)
#             return cleaned_text
        
#         # Fallback: try to get the latest message content
#         try:
#             messages = browser.find_elements(By.CSS_SELECTOR, "[class*='message']")
#             if messages:
#                 latest_message = messages[-1]
#                 text = latest_message.text.strip()
#                 if len(text) > 100:
#                     cleaned_text = clean_response_text(text, question)
#                     return cleaned_text
#         except:
#             pass
        
#         # Last resort: get visible text and filter
#         body_text = browser.find_element(By.TAG_NAME, "body").text
#         if len(body_text) > 200:
#             return clean_response_text(body_text, question)
        
#         return "Could not extract response text"
        
#     except Exception as e:
#         print(f"Error extracting text: {e}")
#         return f"Error extracting response: {str(e)}"

# def clean_response_text(text, question):
#     """Clean and format the response text"""
#     if not text:
#         return ""
    
#     # Split into lines and clean
#     lines = [line.strip() for line in text.split('\n') if line.strip()]
    
#     # Remove duplicates while preserving order
#     seen = set()
#     clean_lines = []
    
#     for line in lines:
#         # Skip very short lines and obvious UI elements
#         if (len(line) > 10 and 
#             line not in seen and 
#             not line.startswith('Share') and
#             not line.startswith('Related') and
#             not line.startswith('Follow') and
#             'perplexity.ai' not in line.lower()):
#             seen.add(line)
#             clean_lines.append(line)
    
#     # Join with proper formatting
#     cleaned_text = '\n'.join(clean_lines)
    
#     # Ensure we have substantial content
#     if len(cleaned_text) < 200:
#         return f"Short response: {cleaned_text}"
    
#     return cleaned_text

# def attempt_copy_with_button(browser, wait):
#     """Try to copy using the copy button with enhanced permission handling"""
#     print("Attempting to copy using copy button...")
    
#     try:
#         # Wait for copy button
#         copy_button = None
#         copy_selectors = [
#             "button[aria-label='Copy']",
#             "button[aria-label*='copy']",
#             "[data-testid='copy-button']",
#             "button svg[data-testid*='copy']"
#         ]
        
#         for selector in copy_selectors:
#             try:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         copy_button = button
#                         break
#                 if copy_button:
#                     break
#             except:
#                 continue
        
#         if not copy_button:
#             print("❌ Copy button not found")
#             return None
        
#         print("✅ Copy button found, attempting to click...")
        
#         # Try different click strategies
#         strategies = [
#             # JavaScript click
#             lambda: browser.execute_script("arguments[0].click();", copy_button),
#             # Action chains with offset
#             lambda: ActionChains(browser).move_to_element(copy_button).move_by_offset(5, 5).click().perform(),
#             # Direct click
#             lambda: copy_button.click()
#         ]
        
#         for i, strategy in enumerate(strategies):
#             try:
#                 print(f"Trying click strategy {i+1}...")
#                 strategy()
#                 print(f"✅ Click strategy {i+1} executed")
                
#                 # Wait and check clipboard
#                 for attempt in range(5):
#                     time.sleep(0.5)
#                     try:
#                         clipboard_content = pyperclip.paste()
#                         if clipboard_content and len(clipboard_content.strip()) > 100:
#                             print(f"✅ Successfully copied via clipboard ({len(clipboard_content)} chars)")
#                             return clipboard_content.strip()
#                     except Exception as e:
#                         if attempt == 0:
#                             print(f"Clipboard error: {e}")
                
#                 print(f"⚠️ Strategy {i+1} worked but clipboard empty")
                
#             except Exception as e:
#                 print(f"❌ Strategy {i+1} failed: {e}")
        
#         return None
        
#     except Exception as e:
#         print(f"Error in copy attempt: {e}")
#         return None

# def get_response_for_question(browser, wait, question):
#     """Get the response for a question using best available method"""
#     print(f"\n📋 Getting response for: {question}")
    
#     # First try copy button method
#     response = attempt_copy_with_button(browser, wait)
    
#     # If copy button fails, use direct text extraction
#     if not response or len(response) < 100:
#         print("🔄 Copy button failed, using direct text extraction...")
#         response = extract_response_text_reliable(browser, question)
    
#     return response

# def save_qa_pair(question, answer, question_number, filename="answers.txt"):
#     """Save question and answer pair with clear formatting"""
#     try:
#         with open(filename, 'a', encoding='utf-8') as f:
#             f.write(f"QUESTION {question_number}: {question}\n")
#             f.write("ANSWER:\n")
#             f.write(f"{answer}\n")
#             f.write("=" * 80 + "\n\n")
#         print(f"✅ Saved Q&A pair {question_number} to {filename}")
#         return True
#     except Exception as e:
#         print(f"❌ Error saving to file: {e}")
#         return False

# def find_input_field(wait):
#     """Find the input field"""
#     selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#         "textarea[contenteditable='true']"
#     ]
    
#     for selector in selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found input field: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("❌ Could not find input field")

# def find_submit_button(wait):
#     """Find the submit button"""
#     selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#         "button[aria-label*='send']"
#     ]
    
#     for selector in selectors:
#         try:
#             button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found submit button: {selector}")
#             return button
#         except:
#             continue
#     return None

# def close_popups(browser):
#     """Close any popups including clipboard permissions"""
#     try:
#         # Try to handle clipboard permission
#         permission_selectors = [
#             "//button[contains(., 'Allow')]",
#             "//button[contains(., 'ALLOW')]",
#             "//button[@aria-label*='allow' or @aria-label*='Allow']"
#         ]
        
#         for selector in permission_selectors:
#             try:
#                 buttons = browser.find_elements(By.XPATH, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         browser.execute_script("arguments[0].click();", button)
#                         print("✅ Clicked Allow for clipboard permission")
#                         time.sleep(2)
#             except:
#                 continue
        
#         # Try escape key
#         body = browser.find_element(By.TAG_NAME, "body")
#         body.send_keys(Keys.ESCAPE)
#         time.sleep(1)
        
#         # Try close buttons
#         close_selectors = [
#             "button[aria-label*='close']",
#             "[data-testid*='close']",
#             ".modal-close",
#             "button:contains('×')"
#         ]
        
#         for selector in close_selectors:
#             try:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         browser.execute_script("arguments[0].click();", button)
#                         print(f"✅ Closed popup: {selector}")
#                         time.sleep(1)
#             except:
#                 continue
                
#     except Exception as e:
#         print(f"⚠️ Popup handling error: {e}")

# def read_questions_from_file(filename="questions.txt"):
#     """Read questions from file"""
#     try:
#         with open(filename, 'r', encoding='utf-8') as f:
#             questions = [line.strip() for line in f if line.strip()]
#         return questions
#     except Exception as e:
#         print(f"❌ Error reading {filename}: {e}")
#         return []

# def main():
#     questions = read_questions_from_file("questions.txt")
    
#     if not questions:
#         print("❌ No questions found in questions.txt")
#         return
    
#     print(f"✅ Loaded {len(questions)} questions")
    
#     # Clear answers file
#     try:
#         open("answers.txt", 'w').close()
#         print("✅ Cleared answers.txt")
#     except:
#         print("⚠️ Could not clear answers.txt")
    
#     # Setup browser
#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
    
#     options.add_argument("--enable-clipboard-api")
#     options.add_experimental_option("prefs", {
#         "profile.default_content_setting_values.notifications": 2,
#         "profile.default_content_settings.popups": 0,
#         "profile.managed_default_content_settings.images": 2,
#         "profile.default_content_setting_values.clipboard": 1,
#     })
#     try:
#         browser = uc.Chrome(options=options)
#         wait = WebDriverWait(browser, 20)
        
#         print("🌐 Navigating to Perplexity AI...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(5)
        
#         # Handle initial popups
#         close_popups(browser)
        
#         for i, question in enumerate(questions, 1):
#             print(f"\n{'='*60}")
#             print(f"🔍 Processing question {i}/{len(questions)}")
#             print(f"Q: {question}")
#             print('='*60)
            
#             # Close popups between questions
#             if i > 1:
#                 close_popups(browser)
#                 time.sleep(2)
            
#             try:
#                 # Find input field
#                 input_field = find_input_field(wait)
#                 browser.execute_script("arguments[0].scrollIntoView();", input_field)
#                 time.sleep(1)
                
#                 # Clear field
#                 input_field.click()
#                 time.sleep(0.5)
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(0.5)
                
#                 # Type question
#                 print("⌨️ Typing question...")
#                 human_type(input_field, question)
#                 time.sleep(1)
                
#                 # Submit question
#                 submit_button = find_submit_button(wait)
#                 if submit_button:
#                     submit_button.click()
#                     print("✅ Question submitted via button")
#                 else:
#                     input_field.send_keys(Keys.ENTER)
#                     print("✅ Question submitted via Enter")
                
#                 # Wait for response
#                 wait_for_response_complete(browser, wait)
                
#                 # Get response
#                 response = get_response_for_question(browser, wait, question)
                
#                 # Save to file - FIXED: pass the question number
#                 if response and len(response) > 100:
#                     save_qa_pair(question, response, i)  # Pass 'i' as question_number
#                     print(f"✅ Successfully saved response ({len(response)} characters)")
#                 else:
#                     print("❌ Response too short or empty")
#                     save_qa_pair(question, "NO VALID RESPONSE RECEIVED", i)
                
#                 # Wait before next question
#                 if i < len(questions):
#                     delay = random.uniform(8, 15)
#                     print(f"⏳ Waiting {delay:.1f} seconds before next question...")
#                     time.sleep(delay)
                    
#             except Exception as e:
#                 print(f"❌ Error processing question {i}: {e}")
#                 save_qa_pair(question, f"ERROR PROCESSING: {str(e)}", i)
#                 continue
        
#         print(f"\n🎉 All {len(questions)} questions processed successfully!")
#         print("📁 Check answers.txt for the results")
        
#     except Exception as e:
#         print(f"❌ Browser error: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("🔒 Browser closed")

# if __name__ == "__main__":
#     main()































































































































































































# import time
# import random
# import undetected_chromedriver as uc
# import pyperclip
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains

# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# def wait_for_copy_button_to_appear(browser, wait, timeout=30):
#     """Wait for copy button to appear after response is generated"""
#     print("Waiting for copy button to appear...")
    
#     copy_button_selectors = [
#         "button[aria-label='Copy']",
#         "button[aria-label*='copy']", 
#         "button[data-state*='copy']",
#         "[data-testid='copy-button']",
#     ]
    
#     for i in range(timeout):
#         for selector in copy_button_selectors:
#             try:
#                 copy_buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in copy_buttons:
#                     if button.is_displayed():
#                         print(f"Found copy button with selector: {selector}")
#                         return button
#             except:
#                 continue
#         time.sleep(1)
    
#     print("Copy button not found within timeout")
#     return None

# def handle_clipboard_permission(browser):
#     """Handle clipboard permission popup more aggressively"""
#     try:
#         # Look for clipboard permission popup - try multiple approaches
#         permission_selectors = [
#             "//button[contains(., 'Allow')]",
#             "//button[contains(., 'ALLOW')]",
#             "//button[contains(@class, 'allow')]",
#             "//button[@aria-label*='allow' or @aria-label*='Allow']",
#             "//div[contains(., 'clipboard')]//button[contains(., 'Allow')]",
#         ]
        
#         for selector in permission_selectors:
#             try:
#                 buttons = browser.find_elements(By.XPATH, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         browser.execute_script("arguments[0].click();", button)
#                         print("✅ Clicked Allow for clipboard permission")
#                         time.sleep(2)
#                         return True
#             except:
#                 continue
                
#     except Exception as e:
#         print(f"Error handling clipboard permission: {e}")
        
#     return False

# def copy_response_enhanced(browser, wait):
#     """Enhanced copy function with better error handling"""
#     try:
#         print("Attempting to copy response...")
        
#         # Always handle clipboard permission first
#         handle_clipboard_permission(browser)
        
#         # Clear clipboard
#         try:
#             pyperclip.copy("")
#             time.sleep(0.5)
#         except:
#             print("Could not clear clipboard")
        
#         # Wait for copy button
#         copy_button = wait_for_copy_button_to_appear(browser, wait, timeout=20)
        
#         if copy_button:
#             print("Copy button found, attempting to click...")
            
#             # Ensure button is clickable
#             try:
#                 wait.until(EC.element_to_be_clickable(copy_button))
#             except:
#                 print("Copy button not clickable, using JS click")
            
#             # Try different click strategies
#             strategies = [
#                 # Strategy 1: JavaScript click
#                 lambda: browser.execute_script("arguments[0].click();", copy_button),
#                 # Strategy 2: ActionChains with offset
#                 lambda: ActionChains(browser).move_to_element_with_offset(copy_button, 5, 5).click().perform(),
#                 # Strategy 3: Direct click
#                 lambda: copy_button.click()
#             ]
            
#             for i, strategy in enumerate(strategies):
#                 try:
#                     print(f"Trying click strategy {i+1}...")
#                     strategy()
#                     print(f"✅ Click strategy {i+1} executed")
                    
#                     # Wait and check clipboard
#                     for check in range(5):
#                         time.sleep(0.5)
#                         try:
#                             clipboard_content = pyperclip.paste()
#                             if clipboard_content and len(clipboard_content.strip()) > 50:
#                                 print(f"✅ Successfully copied response ({len(clipboard_content)} characters)")
#                                 return clipboard_content.strip()
#                         except Exception as e:
#                             if check == 0:
#                                 print(f"Clipboard error: {e}")
                    
#                     print(f"⚠️ Strategy {i+1} worked but clipboard empty")
                    
#                 except Exception as e:
#                     print(f"❌ Strategy {i+1} failed: {e}")
        
#         print("❌ All copy strategies failed, using text extraction")
#         return extract_response_text(browser)
        
#     except Exception as e:
#         print(f"Error in copy_response_enhanced: {e}")
#         return extract_response_text(browser)

# def extract_response_text(browser):
#     """Extract text directly from the response element"""
#     try:
#         print("Extracting response text directly...")
        
#         # Try multiple selectors for Perplexity response content
#         selectors = [
#             ".prose",
#             "[data-testid='search-answer']",
#             "[class*='answer']",
#             "[class*='response']",
#             "[class*='message']",
#         ]
        
#         for selector in selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for element in elements:
#                     text = element.text.strip()
#                     if len(text) > 100:
#                         print(f"✅ Extracted text with selector '{selector}' ({len(text)} chars)")
#                         return clean_text(text)
#             except Exception as e:
#                 continue
        
#         # Fallback: get all text and clean it
#         body = browser.find_element(By.TAG_NAME, "body")
#         all_text = body.text
#         return clean_text(all_text)
        
#     except Exception as e:
#         print(f"Error extracting text: {e}")
#         return "Error: Could not extract response text"

# def clean_text(text):
#     """Clean and format the extracted text"""
#     if not text:
#         return ""
    
#     # Split into lines and clean
#     lines = [line.strip() for line in text.split('\n') if line.strip()]
    
#     # Remove duplicate lines while preserving order
#     seen = set()
#     unique_lines = []
#     for line in lines:
#         if line not in seen and len(line) > 5:  # Skip very short lines
#             seen.add(line)
#             unique_lines.append(line)
    
#     # Join back together with proper formatting
#     cleaned_text = '\n'.join(unique_lines)
    
#     # Ensure it's not too long
#     if len(cleaned_text) > 5000:
#         cleaned_text = cleaned_text[:5000] + "..."
    
#     return cleaned_text

# def wait_for_response_complete(browser, wait, timeout=60):
#     """Wait for response to complete"""
#     print("Waiting for response to complete...")
    
#     # Wait for initial response
#     time.sleep(3)
    
#     # Check for stability
#     last_text = ""
#     stable_count = 0
    
#     for i in range(timeout // 3):
#         current_text = extract_response_text(browser)
        
#         if current_text and len(current_text) > 100:
#             if current_text == last_text:
#                 stable_count += 1
#                 if stable_count >= 2:
#                     print("✅ Response stable and complete")
#                     return True
#             else:
#                 stable_count = 0
#                 last_text = current_text
#                 print(f"Response updating... ({len(current_text)} chars)")
        
#         time.sleep(3)
    
#     print("⏰ Response timeout, proceeding...")
#     return True

# def save_qa_to_file(question, answer, filename="answers.txt"):
#     """Save question and answer with clean formatting"""
#     try:
#         with open(filename, 'a', encoding='utf-8') as file:
#             file.write(f"QUESTION: {question}\n")
#             file.write("ANSWER:\n")
#             file.write(f"{answer}\n")
#             file.write("=" * 80 + "\n\n")
#         print(f"✅ Saved response to {filename}")
#     except Exception as e:
#         print(f"Error saving to file: {e}")

# def find_input_field(wait):
#     """Find the input field"""
#     selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#     ]
    
#     for selector in selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found input field: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("Could not find input field")

# def find_submit_button(wait):
#     """Find the submit button"""
#     selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#     ]
    
#     for selector in selectors:
#         try:
#             button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"✅ Found submit button: {selector}")
#             return button
#         except:
#             continue
#     return None

# def close_popups(browser):
#     """Close any popups"""
#     try:
#         # Try escape key
#         body = browser.find_element(By.TAG_NAME, "body")
#         body.send_keys(Keys.ESCAPE)
#         time.sleep(1)
        
#         # Try close buttons
#         close_selectors = [
#             "button[aria-label*='close']",
#             "[data-testid*='close']",
#             ".modal-close",
#             "button:contains('×')",
#         ]
        
#         for selector in close_selectors:
#             try:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed():
#                         browser.execute_script("arguments[0].click();", button)
#                         print(f"✅ Closed popup: {selector}")
#                         time.sleep(1)
#             except:
#                 continue
                
#     except Exception as e:
#         print(f"Popup closing error: {e}")

# def read_questions_from_file(filename="questions.txt"):
#     """Read questions from file"""
#     try:
#         with open(filename, 'r', encoding='utf-8') as file:
#             questions = [line.strip() for line in file if line.strip()]
#         return questions
#     except Exception as e:
#         print(f"Error reading questions: {e}")
#         return []

# def main():
#     questions = read_questions_from_file("questions.txt")
    
#     if not questions:
#         print("❌ No questions found")
#         return
    
#     print(f"✅ Loaded {len(questions)} questions")
    
#     # Clear answers file
#     try:
#         open("answers.txt", 'w').close()
#         print("✅ Cleared answers.txt")
#     except:
#         print("⚠️ Could not clear answers.txt")
    
#     # Setup browser
#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
    
#     try:
#         browser = uc.Chrome(options=options)
#         wait = WebDriverWait(browser, 20)
        
#         print("🌐 Navigating to Perplexity...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(5)
        
#         # Handle initial popups
#         close_popups(browser)
        
#         for i, question in enumerate(questions, 1):
#             print(f"\n{'='*60}")
#             print(f"🔍 Processing question {i}/{len(questions)}: {question}")
#             print('='*60)
            
#             # Close popups between questions
#             if i > 1:
#                 close_popups(browser)
#                 time.sleep(2)
            
#             try:
#                 # Find and prepare input field
#                 input_field = find_input_field(wait)
#                 browser.execute_script("arguments[0].scrollIntoView();", input_field)
#                 time.sleep(1)
                
#                 # Clear field
#                 input_field.click()
#                 time.sleep(0.5)
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(0.5)
                
#                 # Type question
#                 print("⌨️ Typing question...")
#                 human_type(input_field, question)
#                 time.sleep(1)
                
#                 # Submit
#                 submit_button = find_submit_button(wait)
#                 if submit_button:
#                     submit_button.click()
#                     print("✅ Question submitted")
#                 else:
#                     input_field.send_keys(Keys.ENTER)
#                     print("✅ Question submitted via Enter")
                
#                 # Wait for response
#                 wait_for_response_complete(browser, wait)
                
#                 # Copy response
#                 print("\n📋 Copying response...")
#                 response = copy_response_enhanced(browser, wait)
                
#                 # Save result
#                 if response and len(response) > 100:
#                     save_qa_to_file(question, response)
#                     print(f"✅ Saved response ({len(response)} characters)")
#                 else:
#                     print("❌ Response too short or empty")
#                     save_qa_to_file(question, "NO VALID RESPONSE RECEIVED")
                
#                 # Wait before next question
#                 if i < len(questions):
#                     delay = random.uniform(8, 12)
#                     print(f"⏳ Waiting {delay:.1f} seconds...")
#                     time.sleep(delay)
                    
#             except Exception as e:
#                 print(f"❌ Error processing question {i}: {e}")
#                 save_qa_to_file(question, f"ERROR: {str(e)}")
#                 continue
        
#         print(f"\n🎉 All {len(questions)} questions processed!")
        
#     except Exception as e:
#         print(f"❌ Browser error: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("🔒 Browser closed")

# if __name__ == "__main__":
#     main()








































































































































# import time
# import random
# import undetected_chromedriver as uc
# import pyperclip
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains

# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# def wait_for_copy_button_to_appear(browser, wait, timeout=60):
#     """Wait for copy button to appear after response is generated"""
#     print("Waiting for copy button to appear...")
    
#     copy_button_selectors = [
#         "button[aria-label='Copy']",
#         "button[aria-label*='copy']", 
#         "button[data-state*='copy']",
#         "[data-testid='copy-button']",
#         "button:has(svg.tabler-icon-copy)",
#         ".group\\/button button[aria-label*='Copy']",
#         "button svg[data-testid*='copy'] parent::button",
#         "button[class*='copy']",
#         "[role='button'][aria-label*='copy']",
#         "button[title*='copy']",
#         "button[title*='Copy']"
#     ]
    
#     for i in range(timeout):
#         for selector in copy_button_selectors:
#             try:
#                 copy_buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in copy_buttons:
#                     if button.is_displayed() and button.is_enabled():
#                         print(f"Found copy button with selector: {selector}")
#                         return button
#             except:
#                 continue
        
#         if i % 10 == 0:
#             print(f"Still waiting for copy button... ({i}/{timeout})")
#         time.sleep(1)
    
#     print("Copy button not found within timeout")
#     return None

# def copy_response_with_priority(browser, wait):
#     """Enhanced copy function with clipboard permission handling"""
#     try:
#         # Handle clipboard permission popup first
#         handle_clipboard_permission(browser)
        
#         # Clear clipboard first
#         try:
#             pyperclip.copy("")
#             time.sleep(0.5)
#         except:
#             print("Warning: Could not clear clipboard")
        
#         # Wait for copy button to appear
#         copy_button = wait_for_copy_button_to_appear(browser, wait, timeout=30)  # Reduced timeout
        
#         if copy_button:
#             print("Attempting to copy response using copy button...")
            
#             # Simplified click strategies - focus on what works
#             click_strategies = [
#                 lambda: browser.execute_script("arguments[0].click();", copy_button),
#                 lambda: ActionChains(browser).move_to_element(copy_button).click().perform(),
#                 lambda: copy_button.click()
#             ]
            
#             for i, strategy in enumerate(click_strategies):
#                 try:
#                     print(f"Trying click strategy {i+1}...")
                    
#                     # Scroll to button and ensure it's visible
#                     browser.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", copy_button)
#                     time.sleep(0.5)
                    
#                     # Click using current strategy
#                     strategy()
#                     print(f"Copy button clicked with strategy {i+1}")
                    
#                     # Wait for clipboard to be populated - reduced wait times
#                     for attempt in range(8):  # Reduced attempts
#                         time.sleep(0.3)  # Reduced sleep time
#                         try:
#                             clipboard_text = pyperclip.paste()
#                             if clipboard_text and len(clipboard_text.strip()) > 50:
#                                 print(f"✅ Successfully copied response using copy button ({len(clipboard_text)} characters)")
#                                 return clipboard_text.strip()
#                         except Exception as e:
#                             if attempt == 0:  # Only print error on first attempt
#                                 print(f"Clipboard read error: {e}")
                    
#                     print(f"Strategy {i+1} clicked but clipboard remains empty")
                    
#                 except Exception as e:
#                     print(f"Click strategy {i+1} failed: {e}")
#                     continue
            
#             print("⚠️ All copy button strategies failed, using text extraction")
#         else:
#             print("❌ Copy button not found, using text extraction")
        
#         # Fallback to text extraction
#         return get_response_text_enhanced(browser, wait)
        
#     except Exception as e:
#         print(f"Error in copy_response_with_priority: {e}")
#         return get_response_text_enhanced(browser, wait)

# def handle_clipboard_permission(browser):
#     """Handle clipboard permission popup"""
#     try:
#         # Look for clipboard permission popup
#         allow_selectors = [
#             "//button[contains(text(), 'Allow')]",
#             "//button[@aria-label='Allow']",
#             "//button[contains(@class, 'allow')]",
#             "//button[contains(., 'Allow')]"
#         ]
        
#         for selector in allow_selectors:
#             try:
#                 allow_button = browser.find_element(By.XPATH, selector)
#                 if allow_button.is_displayed():
#                     browser.execute_script("arguments[0].click();", allow_button)
#                     print("✅ Granted clipboard permission")
#                     time.sleep(1)
#                     return True
#             except:
#                 continue
                
#         # If Allow button not found, look for notification and dismiss it
#         notification_selectors = [
#             "[class*='notification']",
#             "[role='alert']", 
#             "[class*='popup']",
#             "[class*='banner']"
#         ]
        
#         for selector in notification_selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for element in elements:
#                     text = element.text.lower()
#                     if 'clipboard' in text or 'copy' in text:
#                         # Try to find dismiss/close button within notification
#                         close_buttons = element.find_elements(By.CSS_SELECTOR, "button")
#                         for btn in close_buttons:
#                             if btn.is_displayed():
#                                 browser.execute_script("arguments[0].click();", btn)
#                                 print("Dismissed clipboard notification")
#                                 time.sleep(1)
#                                 return True
#             except:
#                 continue
                
#     except Exception as e:
#         print(f"Error handling clipboard permission: {e}")
        
#     return False

# def get_response_text_enhanced(browser, wait):
#     """Enhanced text extraction with better selectors"""
#     try:
#         print("Extracting response text directly...")
        
#         # Enhanced selectors for Perplexity responses
#         response_selectors = [
#             # Most specific Perplexity selectors first
#             "[data-testid='search-answer'] .prose",
#             "[data-testid='search-answer']",
#             ".prose",
#             "[class*='answer-content']",
#             "[class*='response-content']", 
#             "[class*='answer']",
#             "[class*='response']",
#             "[class*='result']",
#             "[class*='message'] .prose",
#             "[class*='message']",
#             ".w-full .text-sm",
#             ".min-h-16",
#             "[role='article']",
#             "[data-testid*='answer']",
#             "[data-testid*='response']"
#         ]
        
#         for selector in response_selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     # Get the most recent/latest response
#                     for element in reversed(elements):
#                         text = element.get_attribute('textContent') or element.text
#                         if text and len(text.strip()) > 100:  # Increased minimum length
#                             clean_text = text.strip()
#                             print(f"Extracted response text with selector '{selector}' ({len(clean_text)} characters)")
#                             return clean_text
#             except Exception as e:
#                 print(f"Selector '{selector}' failed: {e}")
#                 continue
        
#         print("Standard selectors failed, trying fallback method")
#         return extract_text_fallback_enhanced(browser)
        
#     except Exception as e:
#         print(f"Error in get_response_text_enhanced: {e}")
#         return extract_text_fallback_enhanced(browser)

# def extract_text_fallback_enhanced(browser):
#     """Enhanced fallback text extraction"""
#     try:
#         print("Using enhanced fallback text extraction...")
        
#         # Try to find main content areas
#         content_selectors = [
#             "main",
#             "[role='main']",
#             ".main-content",
#             "#main",
#             "article",
#             "[role='article']"
#         ]
        
#         for selector in content_selectors:
#             try:
#                 content_area = browser.find_element(By.CSS_SELECTOR, selector)
#                 text = content_area.get_attribute('textContent')
#                 if text and len(text.strip()) > 200:
#                     # Try to extract just the answer portion
#                     lines = text.split('\n')
#                     answer_lines = []
#                     collecting = False
                    
#                     for line in lines:
#                         line = line.strip()
#                         if not line:
#                             continue
                            
#                         # Look for answer indicators
#                         if any(indicator in line.lower() for indicator in ['answer:', 'response:', 'result:']):
#                             collecting = True
#                             continue
                        
#                         if collecting and line:
#                             # Stop if we hit a new question or navigation
#                             if any(stop_word in line.lower() for stop_word in ['question:', 'ask another', 'related:', 'sources:']):
#                                 break
#                             answer_lines.append(line)
                    
#                     if answer_lines:
#                         result = '\n'.join(answer_lines).strip()
#                         if len(result) > 100:
#                             print(f"Extracted text using fallback method ({len(result)} characters)")
#                             return result
#             except:
#                 continue
        
#         # Last resort - get all visible text and try to filter
#         body = browser.find_element(By.TAG_NAME, "body")
#         all_text = body.get_attribute('textContent')
        
#         if all_text and len(all_text) > 500:
#             print("Using last resort text extraction")
#             # Return middle portion assuming it's the answer
#             lines = [line.strip() for line in all_text.split('\n') if line.strip()]
#             if len(lines) > 10:
#                 # Take middle portion, skip navigation and footer
#                 start_idx = max(0, len(lines) // 4)
#                 end_idx = min(len(lines), 3 * len(lines) // 4)
#                 result = '\n'.join(lines[start_idx:end_idx])
#                 if len(result) > 200:
#                     return result[:2000]  # Limit to reasonable length
        
#         return "Failed to extract response text"
        
#     except Exception as e:
#         print(f"Enhanced fallback extraction failed: {e}")
#         return "Error extracting response"

# def save_qa_to_file(question, answer, filename="answers.txt"):
#     try:
#         with open(filename, 'a', encoding='utf-8') as file:
#             file.write(f"QUESTION: {question}\n")
#             file.write(f"ANSWER: {answer}\n")
#             file.write("="*80 + "\n\n")
#         print(f"Saved Q&A to {filename}")
#     except Exception as e:
#         print(f"Error saving to file: {e}")

# def wait_for_response_complete(browser, wait, timeout=90):  # Reduced timeout
#     """Enhanced response waiting with faster detection"""
#     print("Waiting for response to complete...")
    
#     # Wait for thinking indicator to disappear (reduced wait time)
#     thinking_selectors = [
#         "[data-testid='thinking-indicator']",
#         ".thinking",
#         "[class*='thinking']",
#         "[class*='loading']",
#         ".spinner",
#         "[class*='spinner']"
#     ]
    
#     # Check if thinking indicator appears (shorter wait)
#     thinking_appeared = False
#     try:
#         WebDriverWait(browser, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
#             ", ".join(thinking_selectors))))
#         print("Thinking indicator detected")
#         thinking_appeared = True
#     except:
#         print("No thinking indicator detected")
    
#     if thinking_appeared:
#         # Wait for thinking to complete (shorter wait)
#         try:
#             WebDriverWait(browser, 45).until(EC.invisibility_of_element_located((By.CSS_SELECTOR, 
#                 ", ".join(thinking_selectors))))
#             print("Thinking completed")
#         except:
#             print("Thinking timeout, continuing...")
    
#     # Wait for response to stabilize (faster checking)
#     print("Checking response stability...")
#     last_length = 0
#     stable_count = 0
#     min_stable_checks = 2  # Reduced from 3
    
#     for i in range(timeout // 5):  # Check every 5 seconds instead of 3
#         current_text = get_response_text_enhanced(browser, wait)
#         current_length = len(current_text) if current_text else 0
        
#         if current_length > 100:  # Response has substantial content
#             if abs(current_length - last_length) < 50:  # Length is stable
#                 stable_count += 1
#                 print(f"Response stable for {stable_count}/{min_stable_checks} check(s) ({current_length} chars)")
#                 if stable_count >= min_stable_checks:
#                     print("Response is stable and complete!")
#                     return True
#             else:
#                 print(f"Response changing: {current_length} chars (was {last_length})")
#                 stable_count = 0
            
#             last_length = current_length
#         else:
#             print("Waiting for response content...")
        
#         time.sleep(5)  # Increased sleep time since we're checking less frequently
    
#     print("Response wait timeout reached, proceeding...")
#     return True

# def read_questions_from_file(filename="questions.txt"):
#     try:
#         with open(filename, 'r', encoding='utf-8') as file:
#             questions = [line.strip() for line in file if line.strip()]
#         return questions
#     except FileNotFoundError:
#         print(f"Error: {filename} not found. Please make sure the file exists.")
#         return []
#     except Exception as e:
#         print(f"Error reading {filename}: {e}")
#         return []

# def find_input_field(wait):
#     input_selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true'][id*='ask']",
#         "[contenteditable='true']",
#         "textarea[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#         "[role='textbox']",
#         "div[contenteditable='true']",
#         "input[type='text']",
#         "textarea"
#     ]
    
#     for selector in input_selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found input field with selector: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("Could not find input field with any selector")

# def find_submit_button(wait):
#     submit_button_selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#         "button[aria-label*='send']",
#         ".ml-2 > button",
#         "button:has(svg)",
#         "button[class*='submit']",
#         "button[class*='search']",
#         "form button",
#         "button[title*='submit']"
#     ]
    
#     for selector in submit_button_selectors:
#         try:
#             submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found submit button with selector: {selector}")
#             return submit_button
#         except:
#             continue
#     return None

# def close_popups_enhanced(browser, wait):
#     """Enhanced popup closing with clipboard permission handling"""
#     popup_closed = False
    
#     # Handle clipboard permission popup specifically
#     clipboard_popup_selectors = [
#         "button:contains('Allow')",
#         "button[aria-label*='Allow']",
#         "button[class*='allow']",
#         "button:contains('Block')",  # We'll click Allow if found, Block if Allow not found
#         "button[aria-label*='Block']"
#     ]
    
#     # Try to find and allow clipboard access
#     for selector in clipboard_popup_selectors:
#         try:
#             if 'Allow' in selector or 'allow' in selector:
#                 buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#                 for button in buttons:
#                     if button.is_displayed() and ('Allow' in button.text or 'allow' in button.get_attribute('aria-label') or ''):
#                         browser.execute_script("arguments[0].click();", button)
#                         print("Clicked Allow on clipboard permission popup")
#                         time.sleep(2)
#                         popup_closed = True
#                         break
#         except:
#             continue
    
#     # Try escape key first
#     try:
#         body = browser.find_element(By.TAG_NAME, "body")
#         body.send_keys(Keys.ESCAPE)
#         print("Pressed Escape key")
#         time.sleep(1)
#         popup_closed = True
#     except:
#         pass
    
#     # Try clicking close buttons
#     close_selectors = [
#         "button[aria-label*='close']",
#         "button[aria-label*='Close']",
#         "button[class*='close']",
#         "button[title*='close']",
#         "[data-testid*='close']",
#         "[role='button'][aria-label*='close']",
#         ".modal-close",
#         ".dialog-close",
#         "button:contains('×')",
#         "button:contains('Close')"
#     ]
    
#     for selector in close_selectors:
#         try:
#             close_buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#             for button in close_buttons:
#                 if button.is_displayed():
#                     browser.execute_script("arguments[0].click();", button)
#                     print(f"Closed popup with selector: {selector}")
#                     time.sleep(1)
#                     popup_closed = True
#         except:
#             continue
    
#     return popup_closed

# def main():
#     questions = read_questions_from_file("questions.txt")

#     if not questions:
#         print("No questions found. Exiting...")
#         return

#     print(f"Loaded {len(questions)} questions from questions.txt")

#     # Clear answers file
#     try:
#         open("answers.txt", 'w').close()
#         print("Cleared answers.txt file")
#     except:
#         print("Could not clear answers.txt file")

#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--disable-extensions")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
#     options.add_argument("--disable-gpu")
#     options.add_argument("--disable-web-security")
#     options.add_argument("--allow-running-insecure-content")
#     # Add clipboard permission
#     options.add_argument("--enable-clipboard")
#     options.add_experimental_option("prefs", {
#         "profile.default_content_setting_values.notifications": 1,
#         "profile.default_content_settings.popups": 0,
#         "profile.managed_default_content_settings.images": 1
#     })

#     try:
#         print("Initializing browser...")
#         browser = uc.Chrome(options=options, use_subprocess=False)
        
#         # Remove webdriver property
#         browser.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
#         wait = WebDriverWait(browser, 30)

#         print("Navigating to Perplexity AI...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(random.uniform(5, 8))

#         try:
#             wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
#             print("Page loaded successfully!")
            
#             # Close initial popups and handle permissions
#             close_popups_enhanced(browser, wait)
#             time.sleep(2)
            
#             for i, question in enumerate(questions, 1):
#                 print(f"\n{'='*50}")
#                 print(f"Processing question {i}/{len(questions)}")
#                 print(f"Question: {question}")
#                 print('='*50)
                
#                 # Prepare for new question
#                 if i > 1:
#                     close_popups_enhanced(browser, wait)
#                     time.sleep(1)
                
#                 # Find and click input field
#                 input_field = find_input_field(wait)
#                 browser.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", input_field)
#                 time.sleep(0.5)
#                 browser.execute_script("arguments[0].click();", input_field)
                
#                 # Clear and type question
#                 time.sleep(0.5)
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 time.sleep(0.3)
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(0.3)
                
#                 print("Typing question...")
#                 human_type(input_field, question, delay_range=(0.02, 0.08))
#                 time.sleep(0.5)
                
#                 # Submit question
#                 submit_button = find_submit_button(wait)
#                 if submit_button and submit_button.is_enabled():
#                     browser.execute_script("arguments[0].click();", submit_button)
#                     print("Question submitted!")
#                 else:
#                     input_field.send_keys(Keys.ENTER)
#                     print("Question submitted via Enter!")
                
#                 # Wait for response to complete (faster)
#                 wait_for_response_complete(browser, wait)
                
#                 # Priority: Try to copy using copy button first
#                 print("\n--- ATTEMPTING TO COPY RESPONSE ---")
#                 response_text = copy_response_with_priority(browser, wait)
                
#                 # Save result
#                 if response_text and len(response_text.strip()) > 50:
#                     save_qa_to_file(question, response_text, "answers.txt")
#                     print(f"Successfully saved response for question {i} ({len(response_text)} characters)")
#                 else:
#                     print(f"Warning: Response for question {i} is too short or empty")
#                     save_qa_to_file(question, "NO RESPONSE RECEIVED", "answers.txt")
                
#                 # Shorter wait before next question
#                 if i < len(questions):
#                     delay = random.uniform(8, 12)  # Reduced delay
#                     print(f"Waiting {delay:.1f} seconds before next question...")
#                     time.sleep(delay)
            
#             print(f"\nAll {len(questions)} questions processed!")
#             print("Check answers.txt for results")
            
#         except Exception as e:
#             print(f"Error during automation: {e}")
#             browser.save_screenshot("error_screenshot.png")
#             print("Screenshot saved as error_screenshot.png")

#         time.sleep(5)  # Reduced final wait
        
#     except Exception as e:
#         print(f"Error initializing browser: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("Browser closed.")

# if __name__ == "__main__":
#     main()


































































































































































































# import time
# import random
# import undetected_chromedriver as uc
# import pyperclip
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys

# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))

# def copy_response(browser, wait):
#     try:
#         # Try multiple selectors for the copy button
#         copy_button_selectors = [
#             "button[aria-label='Copy']",
#             "button[aria-label*='copy']", 
#             "button[data-state*='copy']",
#             "[data-testid='copy-button']",
#             "button:has(svg.tabler-icon-copy)",
#             ".group\\/button button[aria-label*='Copy']",
#             "button svg[data-testid*='copy']",
#             "button[class*='copy']"
#         ]
        
#         copy_button = None
#         for selector in copy_button_selectors:
#             try:
#                 copy_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#                 print(f"Found copy button with selector: {selector}")
#                 break
#             except:
#                 continue
        
#         if copy_button:
#             # Scroll to the button and click using JavaScript
#             browser.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", copy_button)
#             time.sleep(1)
#             browser.execute_script("arguments[0].click();", copy_button)
#             print("Copy button clicked successfully!")
            
#             # Wait for copy to complete
#             time.sleep(2)
            
#             # Try to get text from clipboard using pyperclip
#             try:
#                 clipboard_text = pyperclip.paste()
#                 if clipboard_text and len(clipboard_text) > 50:
#                     print(f"Successfully copied response using pyperclip ({len(clipboard_text)} characters)")
#                     return clipboard_text
#                 else:
#                     print("Clipboard content too short, falling back to text extraction")
#                     return get_response_text(browser, wait)
#             except Exception as e:
#                 print(f"Error reading clipboard: {e}, falling back to text extraction")
#                 return get_response_text(browser, wait)
#         else:
#             print("Copy button not found, extracting text directly")
#             return get_response_text(browser, wait)
            
#     except Exception as e:
#         print(f"Error copying response: {e}")
#         return get_response_text(browser, wait)

# def get_response_text(browser, wait):
#     try:
#         response_selectors = [
#             "[data-testid='search-answer']",
#             ".prose", 
#             "[class*='answer']",
#             "[class*='response']",
#             "[class*='result']",
#             "[class*='message']",
#             ".w-full .text-sm",
#             ".min-h-16"  # Added more selectors
#         ]
        
#         for selector in response_selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     # Get the latest response (most recent)
#                     response_element = elements[-1]
#                     text = response_element.text.strip()
#                     if text and len(text) > 10:
#                         print(f"Extracted response text directly ({len(text)} characters)")
#                         return text
#             except:
#                 continue
        
#         print("Could not extract response text with selectors, trying fallback method")
#         return extract_text_fallback(browser)
        
#     except Exception as e:
#         print(f"Error extracting response text: {e}")
#         return extract_text_fallback(browser)

# def extract_text_fallback(browser):
#     """Fallback method to extract text from the entire page"""
#     try:
#         # Get all text content and try to identify the response
#         body = browser.find_element(By.TAG_NAME, "body")
#         full_text = body.text
        
#         # Split by lines and look for the response pattern
#         lines = full_text.split('\n')
#         response_lines = []
#         in_response = False
        
#         for line in lines:
#             if any(keyword in line.lower() for keyword in ['answer', 'response', 'result', 'search answer']):
#                 in_response = True
#             if in_response and line.strip():
#                 response_lines.append(line)
#             if in_response and any(keyword in line.lower() for keyword in ['question', 'ask', 'input']):
#                 break
        
#         response_text = '\n'.join(response_lines).strip()
#         if len(response_text) > 50:
#             print(f"Extracted text using fallback method ({len(response_text)} characters)")
#             return response_text
#         else:
#             return "Response text extraction failed"
#     except Exception as e:
#         print(f"Fallback extraction failed: {e}")
#         return "Error extracting response"

# def save_qa_to_file(question, answer, filename="answers.txt"):
#     try:
#         with open(filename, 'a', encoding='utf-8') as file:
#             file.write(f"QUESTION {len(question)}: {question}\n")
#             file.write(f"ANSWER: {answer}\n")
#             file.write("="*80 + "\n\n")
#         print(f"Saved Q&A to {filename}")
#     except Exception as e:
#         print(f"Error saving to file: {e}")

# def wait_for_response(browser, wait, timeout=120):
#     print("Waiting for new response to complete...")
    
#     # Wait for thinking indicator to appear and disappear
#     try:
#         thinking_indicator = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator'], .thinking, [class*='thinking']")))
#         print("Thinking indicator appeared")
#         wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator'], .thinking, [class*='thinking']")))
#         print("Thinking completed")
#     except:
#         print("No thinking indicator detected, waiting fixed time...")
#         time.sleep(10)
    
#     # Wait for response to stabilize
#     last_text = ""
#     stable_count = 0
#     max_stable_checks = 3
    
#     for i in range(timeout // 2):
#         current_text = get_response_text(browser, wait)
        
#         if current_text and len(current_text) > 50:
#             if current_text == last_text:
#                 stable_count += 1
#                 print(f"Response stable for {stable_count} check(s)")
#                 if stable_count >= max_stable_checks:
#                     print("Response completed and stable!")
#                     return current_text
#             else:
#                 print(f"Response still generating... ({len(current_text)} characters)")
#                 last_text = current_text
#                 stable_count = 0
#         else:
#             print("Waiting for response text to appear...")
        
#         time.sleep(2)
    
#     print("Response timeout reached")
#     return last_text if last_text else ""

# def read_questions_from_file(filename="questions.txt"):
#     try:
#         with open(filename, 'r', encoding='utf-8') as file:
#             questions = [line.strip() for line in file if line.strip()]
#         return questions
#     except FileNotFoundError:
#         print(f"Error: {filename} not found. Please make sure the file exists.")
#         return []
#     except Exception as e:
#         print(f"Error reading {filename}: {e}")
#         return []

# def find_input_field(wait):
#     input_selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true'][id*='ask']",
#         "[contenteditable='true']",
#         "textarea[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#         "[role='textbox']",
#         "div[contenteditable='true']"
#     ]
    
#     for selector in input_selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found input field with selector: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("Could not find input field with any selector")

# def find_submit_button(wait):
#     submit_button_selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#         "button[aria-label*='send']",
#         ".ml-2 > button",
#         "button:has(svg)",
#         "button[class*='submit']",
#         "button[class*='search']"
#     ]
    
#     for selector in submit_button_selectors:
#         try:
#             submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found submit button with selector: {selector}")
#             return submit_button
#         except:
#             continue
#     return None

# def close_popups(browser, wait):
#     """More robust popup closing method"""
#     popup_selectors = [
#         # Close buttons
#         "button[aria-label*='close']",
#         "button[class*='close']",
#         "button:contains('Close')",
#         "button:contains('Dismiss')",
#         "button:contains('Got it')",
#         # Modal overlays
#         "[role='dialog'] button:last-child",
#         ".modal button:last-child",
#         # Specific Perplexity popups
#         "[data-testid*='close']",
#         "[class*='dismiss']",
#         "[class*='close']"
#     ]
    
#     # Try CSS selectors first
#     for selector in popup_selectors:
#         try:
#             close_buttons = browser.find_elements(By.CSS_SELECTOR, selector)
#             for button in close_buttons:
#                 if button.is_displayed():
#                     print(f"Closing popup with selector: {selector}")
#                     browser.execute_script("arguments[0].click();", button)
#                     time.sleep(2)
#                     return True
#         except:
#             continue
    
#     # Try Escape key as fallback
#     try:
#         body = browser.find_element(By.TAG_NAME, "body")
#         body.send_keys(Keys.ESCAPE)
#         print("Pressed Escape key to close popup")
#         time.sleep(2)
#         return True
#     except:
#         pass
    
#     return False

# def safe_click_input_field(browser, wait):
#     max_attempts = 3
#     for attempt in range(max_attempts):
#         try:
#             # Close any popups first
#             close_popups(browser, wait)
#             time.sleep(2)
            
#             input_field = find_input_field(wait)
#             # Scroll to input field and click
#             browser.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", input_field)
#             time.sleep(1)
#             browser.execute_script("arguments[0].click();", input_field)
#             print("Input field clicked successfully using JavaScript")
#             return input_field
            
#         except Exception as e:
#             print(f"Attempt {attempt + 1} failed: {e}")
#             if attempt < max_attempts - 1:
#                 time.sleep(3)
#                 if attempt == 1:  # Refresh on second attempt
#                     print("Refreshing page...")
#                     browser.refresh()
#                     time.sleep(5)
#                     wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
#             else:
#                 raise e

# def ensure_ready_for_new_question(browser, wait):
#     print("Ensuring page is ready for new question...")
    
#     # Close any popups
#     close_popups(browser, wait)
    
#     # Wait for page to stabilize
#     time.sleep(3)
    
#     try:
#         # Check if input field is available
#         input_field = find_input_field(wait)
#         if input_field.is_enabled():
#             print("Page is ready for new question")
#             return True
#     except:
#         pass
    
#     # If not ready, try refreshing
#     print("Page not ready, refreshing...")
#     browser.refresh()
#     time.sleep(5)
#     return True

# def main():
#     questions = read_questions_from_file("questions.txt")

#     if not questions:
#         print("No questions found. Exiting...")
#         return

#     print(f"Loaded {len(questions)} questions from questions.txt")

#     try:
#         open("answers.txt", 'w').close()
#         print("Cleared answers.txt file")
#     except:
#         print("Could not clear answers.txt file")

#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--disable-extensions")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
#     options.add_argument("--disable-gpu")
#     options.add_argument("--disable-web-security")
#     options.add_argument("--allow-running-insecure-content")

#     try:
#         print("Initializing browser...")
#         browser = uc.Chrome(options=options, use_subprocess=False)
        
#         # Remove webdriver property
#         browser.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
#         wait = WebDriverWait(browser, 30)

#         print("Navigating to Perplexity AI...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(random.uniform(5, 10))

#         try:
#             wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
#             print("Page loaded successfully!")
            
#             # Initial popup closing
#             close_popups(browser, wait)
#             time.sleep(3)
            
#             for i, question in enumerate(questions, 1):
#                 print(f"\n--- Processing question {i}/{len(questions)} ---")
#                 print(f"Question: {question}")
                
#                 if i > 1:
#                     ensure_ready_for_new_question(browser, wait)
#                     time.sleep(2)
                
#                 input_field = safe_click_input_field(browser, wait)
                
#                 # Clear input field
#                 time.sleep(random.uniform(0.5, 1.5))
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 time.sleep(random.uniform(0.2, 0.5))
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(random.uniform(0.3, 0.7))
                
#                 # Type question
#                 print("Typing question...")
#                 human_type(input_field, question, delay_range=(0.03, 0.15))
#                 time.sleep(random.uniform(0.5, 1.5))
                
#                 # Submit question
#                 submit_button = find_submit_button(wait)
                
#                 if submit_button and submit_button.is_enabled():
#                     time.sleep(random.uniform(0.5, 2))
#                     browser.execute_script("arguments[0].click();", submit_button)
#                     print("Question submitted via button!")
#                 else:
#                     print("Using Enter key to submit...")
#                     input_field.send_keys(Keys.ENTER)
#                     print("Question submitted using Enter key!")
                
#                 # Wait for and capture response
#                 response_text = wait_for_response(browser, wait)
                
#                 # Try to copy response using pyperclip
#                 if not response_text or len(response_text) < 50:
#                     print("Response text too short, trying copy button...")
#                     response_text = copy_response(browser, wait)
                
#                 # Save results
#                 if response_text and len(response_text) > 10:
#                     save_qa_to_file(question, response_text, "answers.txt")
#                     print(f"Successfully saved response for question {i}")
#                 else:
#                     print(f"Warning: Response for question {i} seems empty")
#                     save_qa_to_file(question, "NO RESPONSE RECEIVED", "answers.txt")
                
#                 # Wait before next question
#                 if i < len(questions):
#                     next_delay = random.uniform(8, 15)  # Increased delay
#                     print(f"Waiting {next_delay:.1f} seconds before next question...")
#                     time.sleep(next_delay)
#                 else:
#                     print("All questions completed!")
            
#             print(f"\nAll {len(questions)} questions processed successfully!")
#             print("All answers saved to answers.txt")
            
#         except Exception as e:
#             print(f"Error during automation: {e}")
#             browser.save_screenshot("error_screenshot.png")
#             print("Screenshot saved as error_screenshot.png")

#         print("Waiting 10 seconds before closing...")
#         time.sleep(10)
        
#     except Exception as e:
#         print(f"Error initializing browser: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("Browser closed.")

# if __name__ == "__main__":
#     main()













































































# import time
# import random
# import undetected_chromedriver as uc
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys



# def human_type(element, text, delay_range=(0.05, 0.2)):
#     for char in text:
#         element.send_keys(char)
#         time.sleep(random.uniform(*delay_range))



# def copy_response(browser, wait):
#     try:
#         # Try multiple selectors for the copy button
#         copy_button_selectors = [
#             "button[aria-label='Copy']",
#             "button[aria-label*='copy']",
#             "button[data-state*='copy']",
#             "[data-testid='copy-button']",
#             "button:has(svg.tabler-icon-copy)",
#             ".group\\/button button[aria-label*='Copy']"
#         ]
        
#         copy_button = None
#         for selector in copy_button_selectors:
#             try:
#                 copy_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#                 print(f"Found copy button with selector: {selector}")
#                 break
#             except:
#                 continue
        
#         if copy_button:
#             # Use JavaScript to click the copy button
#             browser.execute_script("arguments[0].click();", copy_button)
#             print("Copy button clicked successfully!")
            
#             # Wait a moment for the copy to complete
#             time.sleep(1)
            
           
#             return get_response_text(browser, wait)
#         else:
#             print("Copy button not found, extracting text directly")
#             return get_response_text(browser, wait)
            
#     except Exception as e:
#         print(f"Error copying response: {e}")
#         # Fallback: extract text directly
#         return get_response_text(browser, wait)





# def get_response_text(browser, wait):
#     try:
#         response_selectors = [
#             "[data-testid='search-answer']",
#             ".prose", 
#             "[class*='answer']",
#             "[class*='response']",
#             "[class*='result']",
#             "[class*='message']"
#         ]
        
#         for selector in response_selectors:
#             try:
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     # Get the latest response
#                     response_element = elements[-1]
#                     text = response_element.text.strip()
#                     if text and len(text) > 10:  
#                         print(f"Extracted response text ({len(text)} characters)")
#                         return text
#             except:
#                 continue
        
#         print("Could not extract response text")
#         return "Response text extraction failed"
        
#     except Exception as e:
#         print(f"Error extracting response text: {e}")
#         return "Error extracting response"




# def save_qa_to_file(question, answer, filename="answers.txt"):
#     try:
#         with open(filename, 'a', encoding='utf-8') as file:
#             file.write(f"QUESTION {len(question)}: {question}\n")
#             file.write(f"ANSWER: {answer}\n")
#             file.write("="*80 + "\n\n")
#         print(f"Saved Q&A to {filename}")
#     except Exception as e:
#         print(f"Error saving to file: {e}")




# def wait_for_response(browser, wait, timeout=120):
#     print("Waiting for new response to complete...")
    
#     # First, wait for thinking indicator to appear (new response starting)
#     try:
#         wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator']")))
#         print("Thinking indicator appeared - new response starting")
#     except:
#         print("No thinking indicator detected, but continuing...")
    
#     # Now wait for thinking to complete and new response to appear
#     try:
#         # Wait for thinking indicator to disappear
#         wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-testid='thinking-indicator']")))
#         print("Thinking completed")
        
#         # Wait a moment for the response to start rendering
#         time.sleep(3)
        
#         # Find the LATEST response container
#         response_selectors = [
#             "[data-testid='search-answer']",
#             ".prose", 
#             "[class*='answer']",
#             "[class*='response']",
#             "[class*='result']"
#         ]
        
#         response_element = None
#         for selector in response_selectors:
#             try:
#                 # Get all matching elements and take the last one (most recent)
#                 elements = browser.find_elements(By.CSS_SELECTOR, selector)
#                 if elements:
#                     response_element = elements[-1]  # Get the latest response
#                     print(f"Found latest response container with selector: {selector}")
#                     break
#             except:
#                 continue
        
#         if response_element:
#             # Wait for NEW text to appear and stabilize
#             last_text = ""
#             stable_count = 0
#             max_stable_checks = 3
#             empty_checks = 0
#             max_empty_checks = 5
            
#             for i in range(timeout // 2):
#                 try:
#                     current_text = response_element.text.strip()
                    
#                     if not current_text or len(current_text) < 50:
#                         empty_checks += 1
#                         print(f"Waiting for response text to appear... ({empty_checks}/{max_empty_checks})")
#                         if empty_checks >= max_empty_checks:
#                             print("Response seems empty, moving on...")
#                             return ""  # Return empty string if no text
#                     elif current_text and current_text != last_text:
#                         print(f"Response generating... ({len(current_text)} characters)")
#                         last_text = current_text
#                         stable_count = 0
#                         empty_checks = 0
#                     elif current_text and current_text == last_text:
#                         stable_count += 1
#                         print(f"Response stable for {stable_count} check(s)")
                        
#                         if stable_count >= max_stable_checks:
#                             print("New response completed and stable!")
#                             time.sleep(2)
#                             return last_text  # Return the final text
                    
#                     time.sleep(2)
                    
#                 except Exception as e:
#                     print(f"Error checking response text: {e}")
#                     time.sleep(2)
            
#             print("Response timeout reached")
#             return last_text if last_text else ""
            
#         else:
#             print("No response element found, waiting fixed time...")
#             time.sleep(20)
#             return ""
            
#     except Exception as e:
#         print(f"Error waiting for response: {e}")
#         time.sleep(20)
#         return ""




# def read_questions_from_file(filename="questions.txt"):
#     try:
#         with open(filename, 'r', encoding='utf-8') as file:
#             questions = [line.strip() for line in file if line.strip()]
#         return questions
#     except FileNotFoundError:
#         print(f"Error: {filename} not found. Please make sure the file exists.")
#         return []
#     except Exception as e:
#         print(f"Error reading {filename}: {e}")
#         return []




# def find_input_field(wait):
#     input_selectors = [
#         "[id='ask-input'][contenteditable='true']",
#         "[contenteditable='true'][id*='ask']",
#         "[contenteditable='true']",
#         "textarea[contenteditable='true']",
#         ".ProseMirror",
#         "[data-testid='search-input']",
#         "[role='textbox']",
#         "div[contenteditable='true']"
#     ]
    
#     for selector in input_selectors:
#         try:
#             element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found input field with selector: {selector}")
#             return element
#         except:
#             continue
#     raise Exception("Could not find input field with any selector")




# def find_submit_button(wait):
#     submit_button_selectors = [
#         "[data-testid='submit-button']",
#         "button[type='submit']",
#         "button[aria-label*='submit']",
#         "button[aria-label*='search']",
#         "button[aria-label*='send']",
#         ".ml-2 > button",
#         "button:has(svg)",
#         "button[class*='submit']",
#         "button[class*='search']"
#     ]
    
#     for selector in submit_button_selectors:
#         try:
#             submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
#             print(f"Found submit button with selector: {selector}")
#             return submit_button
#         except:
#             continue
#     return None




# def close_popups(browser, wait):
#     popup_selectors = [
#         "//button[.//div[contains(text(), 'Close')]]",
#         "//button[contains(@class, 'close')]",
#         "//button[@aria-label='Close']",
#         "//div[@role='dialog']//button[contains(text(), 'Close')]",
#         "//button[contains(text(), 'Close')]",
#         "//div[contains(@class, 'modal')]//button[contains(text(), 'Close')]"
#     ]
    
#     for selector in popup_selectors:
#         try:
#             close_buttons = browser.find_elements(By.XPATH, selector)
#             for button in close_buttons:
#                 if button.is_displayed():
#                     print(f"Found and clicking close button with selector: {selector}")
#                     browser.execute_script("arguments[0].click();", button)
#                     time.sleep(2)
#                     print("Popup closed successfully!")
#                     return True
#         except Exception as e:
#             continue
    
#     try:
#         overlay = browser.find_elements(By.CSS_SELECTOR, "div[class*='overlay'], div[class*='backdrop'], div[class*='modal']")
#         for element in overlay:
#             if element.is_displayed():
#                 browser.execute_script("arguments[0].click();", element)
#                 time.sleep(1)
#                 print("Clicked overlay to close popup")
#                 return True
#     except:
#         pass
    
#     return False



# def safe_click_input_field(browser, wait):
#     max_attempts = 3
#     for attempt in range(max_attempts):
#         try:
#             if close_popups(browser, wait):
#                 time.sleep(2)
            
#             input_field = find_input_field(wait)
#             browser.execute_script("arguments[0].click();", input_field)
#             print("Input field clicked successfully using JavaScript")
#             return input_field
            
#         except Exception as e:
#             print(f"Attempt {attempt + 1} failed: {e}")
#             if attempt < max_attempts - 1:
#                 time.sleep(2)
#                 if attempt == 1:
#                     print("Refreshing page...")
#                     browser.refresh()
#                     time.sleep(5)
#                     wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
#             else:
#                 raise e




# def ensure_ready_for_new_question(browser, wait):
#     print("Ensuring page is ready for new question...")
    
#     close_popups(browser, wait)
    
#     try:
#         submit_button = find_submit_button(wait)
#         if submit_button and submit_button.is_enabled():
#             print("Page is ready for new question")
#             return True
#     except:
#         pass
    
#     time.sleep(3)
#     return True




# def main():
#     questions = read_questions_from_file("questions.txt")

#     if not questions:
#         print("No questions found. Exiting...")
#         return

#     print(f"Loaded {len(questions)} questions from questions.txt")

#     try:
#         open("answers.txt", 'w').close()
#         print("Cleared answers.txt file")
#     except:
#         print("Could not clear answers.txt file")

#     options = uc.ChromeOptions()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--disable-extensions")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--start-maximized")
#     options.add_argument("--disable-gpu")

#     try:
#         print("Initializing browser...")
#         browser = uc.Chrome(options=options, use_subprocess=False)
        
#         browser.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
#         wait = WebDriverWait(browser, 30)

#         print("Navigating to Perplexity AI...")
#         browser.get("https://www.perplexity.ai")
#         time.sleep(random.uniform(3, 7))

#         try:
#             wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
#             print("Page loaded successfully!")
            
#             close_popups(browser, wait)
#             time.sleep(2)
            
#             for i, question in enumerate(questions, 1):
#                 print(f"\n--- Processing question {i}/{len(questions)} ---")
#                 print(f"Question: {question}")
                
#                 if i > 1:
#                     ensure_ready_for_new_question(browser, wait)
#                     time.sleep(2)
                
#                 input_field = safe_click_input_field(browser, wait)
                
#                 time.sleep(random.uniform(0.5, 1.5))
#                 input_field.send_keys(Keys.CONTROL + 'a')
#                 time.sleep(random.uniform(0.2, 0.5))
#                 input_field.send_keys(Keys.DELETE)
#                 time.sleep(random.uniform(0.3, 0.7))
                
#                 print("Typing question...")
#                 human_type(input_field, question, delay_range=(0.03, 0.15))
#                 time.sleep(random.uniform(0.5, 1.5))
                
#                 submit_button = find_submit_button(wait)
                
#                 if submit_button:
#                     time.sleep(random.uniform(0.5, 2))
#                     browser.execute_script("arguments[0].click();", submit_button)
#                     print("Question submitted!")
#                 else:
#                     print("Using Enter key to submit...")
#                     input_field.send_keys(Keys.ENTER)
#                     print("Question submitted using Enter key!")
                
#                 # Wait for response and get the text
#                 response_text = wait_for_response(browser, wait)
                
#                 # If wait_for_response didn't return text, try to copy/extract it
#                 if not response_text or len(response_text) < 50:
#                     print("Response text not captured properly, trying to copy/extract...")
#                     response_text = copy_response(browser, wait)
                
#                 # Save question and answer to file
#                 if response_text and len(response_text) > 10:
#                     save_qa_to_file(question, response_text, "answers.txt")
#                     print(f"Successfully saved response for question {i}")
#                 else:
#                     print(f"Warning: Response for question {i} seems empty or too short")
#                     save_qa_to_file(question, "NO RESPONSE RECEIVED", "answers.txt")
                
#                 if i < len(questions):
#                     next_delay = random.uniform(5, 10)
#                     print(f"Waiting {next_delay:.1f} seconds before next question...")
#                     time.sleep(next_delay)
#                 else:
#                     print("All questions completed!")
            
#             print(f"\nAll {len(questions)} questions processed successfully!")
#             print("All answers saved to answers.txt")
            
#         except Exception as e:
#             print(f"Error during automation: {e}")
#             browser.save_screenshot("error_screenshot.png")
#             print("Screenshot saved as error_screenshot.png")

#         print("Waiting 15 seconds before closing...")
#         time.sleep(15)
        
#     except Exception as e:
#         print(f"Error initializing browser: {e}")
#     finally:
#         if 'browser' in locals():
#             browser.quit()
#             print("Browser closed.")



# if __name__ == "__main__":
#     main()