"""
Job Board Authentication Module
Handles login and job scraping for popular job boards
"""

import streamlit as st
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from bs4 import BeautifulSoup
import os

class JobBoardAuth:
    def __init__(self):
        self.driver = None
        self.session = requests.Session()
    
    def setup_driver(self, headless=True):
        """Setup Chrome WebDriver"""
        try:
            st.info("🔧 Setting up Chrome browser...")
            
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service
            
            chrome_options = Options()
            if headless:
                chrome_options.add_argument("--headless")
                st.info("🔇 Running in headless mode")
            else:
                st.info("🖥️ Browser window will open")
                
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            # Use webdriver-manager to handle Chrome driver
            st.info("📥 Downloading Chrome driver if needed...")
            service = Service(ChromeDriverManager().install())
            
            st.info("🚀 Starting Chrome browser...")
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove automation detection
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            st.success("✅ Chrome browser ready!")
            return True
            
        except ImportError as e:
            st.error("❌ Missing required packages:")
            st.error("Please install: pip install selenium webdriver-manager")
            st.code(f"ImportError: {str(e)}")
            return False
            
        except Exception as e:
            st.error(f"❌ Failed to setup browser: {str(e)}")
            
            # Provide specific troubleshooting based on error type
            error_str = str(e).lower()
            if "chrome" in error_str and "not found" in error_str:
                st.error("🔧 **Chrome Installation Issue**")
                st.info("💡 Please install Google Chrome from: https://www.google.com/chrome/")
            elif "permission" in error_str:
                st.error("🔧 **Permission Issue**")
                st.info("💡 Try running with administrator privileges")
            elif "timeout" in error_str:
                st.error("🔧 **Network Issue**")
                st.info("💡 Check your internet connection for downloading Chrome driver")
            else:
                st.error("🔧 **General Browser Setup Issue**")
                st.info("💡 Try restarting the app or check Chrome installation")
            
            return False
    
    def linkedin_auth(self, email, password):
        """Authenticate with LinkedIn"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):  # Show browser for login
                    return False
            
            st.info("🔐 Logging into LinkedIn...")
            
            # Navigate to LinkedIn login
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for login form
            wait = WebDriverWait(self.driver, 10)
            
            # Enter credentials
            email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
            password_field = self.driver.find_element(By.ID, "password")
            
            email_field.send_keys(email)
            password_field.send_keys(password)
            
            # Click login button
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            # Wait for redirect and check if login successful
            time.sleep(3)
            
            # Check if we're on the feed page (successful login)
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                st.success("✅ LinkedIn login successful!")
                return True
            else:
                # Check for 2FA or other challenges
                if "challenge" in self.driver.current_url:
                    st.warning("⚠️ LinkedIn requires additional verification. Please complete in the browser window.")
                    return "2FA_REQUIRED"
                else:
                    st.error("❌ LinkedIn login failed. Please check credentials.")
                    return False
                    
        except Exception as e:
            st.error(f"LinkedIn authentication error: {str(e)}")
            return False
    
    def indeed_auth(self, email, password):
        """Authenticate with Indeed"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):
                    return False
            
            st.info("🔐 Logging into Indeed...")
            
            self.driver.get("https://secure.indeed.com/account/login")
            
            wait = WebDriverWait(self.driver, 10)
            
            # Enter credentials
            email_field = wait.until(EC.presence_of_element_located((By.ID, "login-email-input")))
            password_field = self.driver.find_element(By.ID, "login-password-input")
            
            email_field.send_keys(email)
            password_field.send_keys(password)
            
            # Click login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            time.sleep(3)
            
            if "account" in self.driver.current_url or "profile" in self.driver.current_url:
                st.success("✅ Indeed login successful!")
                return True
            else:
                st.error("❌ Indeed login failed.")
                return False
                
        except Exception as e:
            st.error(f"Indeed authentication error: {str(e)}")
            return False
    
    def glassdoor_auth(self, email, password):
        """Authenticate with Glassdoor"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):
                    return False
            
            st.info("🔐 Logging into Glassdoor...")
            
            self.driver.get("https://www.glassdoor.com/profile/login_input.htm")
            
            wait = WebDriverWait(self.driver, 10)
            
            # Enter credentials
            email_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
            password_field = self.driver.find_element(By.NAME, "password")
            
            email_field.send_keys(email)
            password_field.send_keys(password)
            
            # Click login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            time.sleep(3)
            
            if "member" in self.driver.current_url or "profile" in self.driver.current_url:
                st.success("✅ Glassdoor login successful!")
                return True
            else:
                st.error("❌ Glassdoor login failed.")
                return False
                
        except Exception as e:
            st.error(f"Glassdoor authentication error: {str(e)}")
            return False
    
    def fetch_job_with_auth(self, url, job_board="auto"):
        """Fetch job description using authenticated session"""
        try:
            if not self.driver:
                st.error("No authenticated session available")
                return None
            
            st.info(f"🔍 Fetching job from {job_board}...")
            st.write(f"Debug: Navigating to {url}")
            
            # Navigate to job URL
            self.driver.get(url)
            st.write(f"Debug: Navigation completed to {self.driver.current_url}")
            
            time.sleep(3)
            st.write("Debug: Waited 3 seconds for page load")
            
            # Extract job content based on job board
            if "linkedin.com" in url or job_board == "linkedin":
                st.write("Debug: Using LinkedIn extraction")
                return self._extract_linkedin_job()
            elif "indeed.com" in url or job_board == "indeed":
                st.write("Debug: Using Indeed extraction")
                return self._extract_indeed_job()
            elif "glassdoor.com" in url or job_board == "glassdoor":
                st.write("Debug: Using Glassdoor extraction")
                return self._extract_glassdoor_job()
            else:
                st.write("Debug: Using generic extraction")
                # Generic extraction
                return self._extract_generic_job()
                
        except Exception as e:
            st.error(f"Error fetching job: {str(e)}")
            st.write(f"Debug: Exception details - {type(e).__name__}: {str(e)}")
            return None
    
    def _extract_linkedin_job(self):
        """Extract job description from LinkedIn"""
        try:
            st.write("Debug: Starting LinkedIn job extraction")
            
            # Wait for job content to load
            wait = WebDriverWait(self.driver, 10)
            st.write("Debug: WebDriverWait initialized")
            
            # Try multiple selectors for job description
            selectors = [
                ".jobs-search__job-details--container",
                ".jobs-description-content__text",
                ".jobs-box__html-content",
                "[data-job-id]",
                ".job-description",
                ".description",
                ".job-details"
            ]
            
            st.write(f"Debug: Trying {len(selectors)} different selectors")
            
            job_content = ""
            used_selector = None
            
            for i, selector in enumerate(selectors):
                try:
                    st.write(f"Debug: Trying selector {i+1}: {selector}")
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    st.write(f"Debug: Found {len(elements)} elements with selector {selector}")
                    
                    if elements:
                        job_content = elements[0].text
                        used_selector = selector
                        st.write(f"Debug: Content extracted with selector: {selector}")
                        break
                except Exception as sel_e:
                    st.write(f"Debug: Selector {selector} failed: {str(sel_e)}")
                    continue
            
            if job_content and len(job_content) > 50:
                st.success(f"✅ LinkedIn job extracted ({len(job_content)} characters) using selector: {used_selector}")
                return job_content
            else:
                st.write("Debug: No content from selectors, trying page source fallback")
                # Fallback to page source
                page_source = self.driver.page_source
                st.write(f"Debug: Page source length: {len(page_source)} characters")
                
                soup = BeautifulSoup(page_source, 'html.parser')
                
                # Remove script and style tags
                for script in soup(["script", "style"]):
                    script.extract()
                
                job_content = soup.get_text()
                st.write(f"Debug: Extracted text length: {len(job_content)} characters")
                
                # Clean up text
                lines = (line.strip() for line in job_content.splitlines())
                job_content = '\n'.join(line for line in lines if line)
                
                if len(job_content) > 100:
                    st.info(f"📄 Used page source fallback ({len(job_content)} characters)")
                    return job_content[:5000]  # Limit to 5000 chars
                else:
                    st.warning("⚠️ Insufficient content even from page source")
                    return job_content
                
        except Exception as e:
            st.error(f"LinkedIn extraction error: {str(e)}")
            st.write(f"Debug: Exception type: {type(e).__name__}")
            return None
    
    def _extract_indeed_job(self):
        """Extract job description from Indeed"""
        try:
            # Indeed job description selectors
            selectors = [
                ".jobsearch-jobDescriptionText",
                ".job-description",
                "#jobDescriptionText"
            ]
            
            job_content = ""
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        job_content = elements[0].text
                        break
                except:
                    continue
            
            if job_content:
                st.success(f"✅ Indeed job extracted ({len(job_content)} characters)")
                return job_content
            else:
                return self.driver.find_element(By.TAG_NAME, "body").text[:5000]
                
        except Exception as e:
            st.error(f"Indeed extraction error: {str(e)}")
            return None
    
    def _extract_glassdoor_job(self):
        """Extract job description from Glassdoor"""
        try:
            selectors = [
                ".jobDescriptionContent",
                ".desc",
                ".job-description"
            ]
            
            job_content = ""
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        job_content = elements[0].text
                        break
                except:
                    continue
            
            if job_content:
                st.success(f"✅ Glassdoor job extracted ({len(job_content)} characters)")
                return job_content
            else:
                return self.driver.find_element(By.TAG_NAME, "body").text[:5000]
                
        except Exception as e:
            st.error(f"Glassdoor extraction error: {str(e)}")
            return None
    
    def _extract_generic_job(self):
        """Generic job extraction for other sites"""
        try:
            # Get page text
            page_text = self.driver.find_element(By.TAG_NAME, "body").text
            
            if len(page_text) > 200:
                st.success(f"✅ Job content extracted ({len(page_text)} characters)")
                return page_text[:5000]
            else:
                st.warning("⚠️ Limited content found on page")
                return page_text
                
        except Exception as e:
            st.error(f"Generic extraction error: {str(e)}")
            return None
    
    def login_to_linkedin(self):
        """Interactive LinkedIn login wrapper"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):
                    return False
            
            st.info("🔐 Opening LinkedIn login page...")
            st.info("👆 Please complete the login in the browser window that opens")
            
            # Navigate to LinkedIn login
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for user to complete login manually
            st.info("⏳ Waiting for you to complete login in the browser...")
            st.info("✅ After logging in, the system will detect when you're on the LinkedIn homepage")
            
            # Wait up to 60 seconds for successful login
            for i in range(60):
                time.sleep(1)
                current_url = self.driver.current_url
                
                # Check if user has successfully logged in
                if any(indicator in current_url for indicator in ["feed", "mynetwork", "notifications"]):
                    st.success("✅ LinkedIn login detected!")
                    return True
                
                # Update progress
                if i % 5 == 0:
                    st.info(f"⏳ Still waiting... ({60-i}s remaining)")
            
            st.warning("⏰ Login timeout. Please try again.")
            return False
            
        except Exception as e:
            st.error(f"LinkedIn login error: {str(e)}")
            return False
    
    def login_to_indeed(self):
        """Interactive Indeed login wrapper"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):
                    return False
            
            st.info("🔐 Opening Indeed login page...")
            st.info("👆 Please complete the login in the browser window that opens")
            
            self.driver.get("https://secure.indeed.com/account/login")
            
            # Wait for user to complete login
            st.info("⏳ Waiting for you to complete login in the browser...")
            
            for i in range(60):
                time.sleep(1)
                current_url = self.driver.current_url
                
                if any(indicator in current_url for indicator in ["account", "profile", "resume"]):
                    st.success("✅ Indeed login detected!")
                    return True
                
                if i % 5 == 0:
                    st.info(f"⏳ Still waiting... ({60-i}s remaining)")
            
            st.warning("⏰ Login timeout. Please try again.")
            return False
            
        except Exception as e:
            st.error(f"Indeed login error: {str(e)}")
            return False
    
    def login_to_glassdoor(self):
        """Interactive Glassdoor login wrapper"""
        try:
            if not self.driver:
                if not self.setup_driver(headless=False):
                    return False
            
            st.info("🔐 Opening Glassdoor login page...")
            st.info("👆 Please complete the login in the browser window that opens")
            
            self.driver.get("https://www.glassdoor.com/profile/login_input.htm")
            
            # Wait for user to complete login
            st.info("⏳ Waiting for you to complete login in the browser...")
            
            for i in range(60):
                time.sleep(1)
                current_url = self.driver.current_url
                
                if any(indicator in current_url for indicator in ["member", "profile", "account"]):
                    st.success("✅ Glassdoor login detected!")
                    return True
                
                if i % 5 == 0:
                    st.info(f"⏳ Still waiting... ({60-i}s remaining)")
            
            st.warning("⏰ Login timeout. Please try again.")
            return False
            
        except Exception as e:
            st.error(f"Glassdoor login error: {str(e)}")
            return False

    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
            self.driver = None

# Session management
def get_job_auth():
    """Get or create job board authentication instance"""
    if 'job_auth' not in st.session_state:
        st.session_state.job_auth = JobBoardAuth()
    return st.session_state.job_auth

def clear_auth_session():
    """Clear authentication session"""
    if 'job_auth' in st.session_state:
        st.session_state.job_auth.cleanup()
        del st.session_state.job_auth
    
    # Clear stored credentials
    auth_keys = ['linkedin_logged_in', 'indeed_logged_in', 'glassdoor_logged_in']
    for key in auth_keys:
        if key in st.session_state:
            del st.session_state[key]