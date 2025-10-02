#!/usr/bin/env python3
"""
Enhanced Resume Tailor Pro with URL Conversion and Job Board Authentication
Uses OpenAI API directly for reliable resume tailoring with job board integration
"""

import streamlit as st
import os
from direct_tailoring import tailor_resume_with_openai, extract_job_keywords
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv
import PyPDF2
import docx
import io
import re

# Check if job_auth module is available
try:
    from job_auth import get_job_auth, clear_auth_session
    JOB_AUTH_AVAILABLE = True
except ImportError:
    JOB_AUTH_AVAILABLE = False

# Load environment variables from .env file
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Resume Tailor Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

def validate_url(url):
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def convert_linkedin_url(url):
    """Convert various LinkedIn URL formats to direct job view format"""
    # Extract job ID from various LinkedIn URL formats
    job_id_patterns = [
        r'currentJobId=(\d+)',  # Collections and search URLs
        r'/jobs/view/(\d+)',    # Direct job view URLs
        r'jobId=(\d+)',         # Alternative parameter name
    ]
    
    job_id = None
    for pattern in job_id_patterns:
        match = re.search(pattern, url)
        if match:
            job_id = match.group(1)
            break
    
    if job_id and 'linkedin.com' in url:
        return f"https://www.linkedin.com/jobs/view/{job_id}"
    
    return url  # Return original if not LinkedIn or no job ID found

def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return None

def extract_text_from_docx(docx_file):
    """Extract text from uploaded DOCX file"""
    try:
        doc = docx.Document(docx_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text.strip()
    except Exception as e:
        st.error(f"Error reading DOCX: {str(e)}")
        return None

def fetch_job_description_basic(url):
    """Basic job description fetching without authentication"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Simple text extraction (you might want to use BeautifulSoup for better parsing)
        content = response.text
        
        # Basic cleanup - remove HTML tags and extract meaningful content
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
        
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching job description: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error processing job description: {str(e)}")
        return None

def main():
    st.title("🎯 Resume Tailor Pro")
    st.markdown("### Transform your resume to match any job posting!")
    
    # Check for session state job description
    if 'fetched_job_description' in st.session_state and st.session_state.fetched_job_description:
        st.success("✅ Job description loaded from previous fetch!")
        with st.expander("📄 View Loaded Job Description"):
            st.text_area("Job Description", st.session_state.fetched_job_description, height=150, disabled=True)
    
    # Two columns layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📋 Job Information")
        
        # Option 1: URL
        job_url = st.text_input(
            "Job Posting URL (optional)",
            placeholder="https://www.linkedin.com/jobs/view/12345 or collections URL"
        )
        
        # Show URL conversion if LinkedIn URL is detected
        if job_url and "linkedin.com" in job_url.lower():
            converted_url = convert_linkedin_url(job_url)
            if converted_url != job_url:
                st.info(f"🔗 **URL Converted for better compatibility:**")
                st.code(f"Original: {job_url}")
                st.code(f"Converted: {converted_url}")
                job_url = converted_url  # Use converted URL
                st.success("✅ Using optimized LinkedIn job URL format")
        
        # Authentication and fetch status
        if JOB_AUTH_AVAILABLE:
            linkedin_status = "✅ Logged In" if st.session_state.get('linkedin_logged_in') else "❌ Not Logged In"
            indeed_status = "✅ Logged In" if st.session_state.get('indeed_logged_in') else "❌ Not Logged In"
            glassdoor_status = "✅ Logged In" if st.session_state.get('glassdoor_logged_in') else "❌ Not Logged In"
            
            with st.expander("🔐 Authentication Status"):
                st.write(f"LinkedIn: {linkedin_status}")
                st.write(f"Indeed: {indeed_status}")
                st.write(f"Glassdoor: {glassdoor_status}")
            
            with st.expander("💡 LinkedIn URL Tips"):
                st.markdown("""
                **Supported LinkedIn URL formats:**
                - Direct job: `https://www.linkedin.com/jobs/view/12345`
                - Collections: `https://www.linkedin.com/jobs/collections/recommended/?currentJobId=12345`
                - Search results: `https://www.linkedin.com/jobs/search/?currentJobId=12345`
                
                **The app automatically converts these to the optimal format!**
                """)
        
        # Fetch job description button
        job_description = ""
        if 'fetched_job_description' in st.session_state and st.session_state.fetched_job_description:
            job_description = st.session_state.fetched_job_description
            st.success(f"✅ Job description loaded from session ({len(job_description)} chars)")
        else:
            st.info("ℹ️ No job description in session state yet")
        
        if job_url and validate_url(job_url):
            if JOB_AUTH_AVAILABLE:
                # Determine which job board this is
                job_board = None
                if "linkedin.com" in job_url.lower():
                    job_board = "linkedin"
                elif "indeed.com" in job_url.lower():
                    job_board = "indeed"
                elif "glassdoor.com" in job_url.lower():
                    job_board = "glassdoor"
                
                if job_board:
                    login_status_key = f"{job_board}_logged_in"
                    
                    # Show fetch options based on login status
                    if st.session_state.get(login_status_key, False):
                        st.success(f"✅ Ready to fetch from {job_board.title()}")
                        
                        if st.button(f"🔐 Fetch with {job_board.title()} Login", type="primary"):
                            st.write("🔍 **Debugging authenticated fetch process:**")
                            st.write(f"- 🎯 Target URL: {job_url}")
                            st.write(f"- 🔐 Authentication: {job_board.title()}")
                            st.write(f"- ✅ Login status: Confirmed")
                            st.write("- 🚀 Proceeding with authenticated fetch...")
                            
                            with st.spinner(f"Fetching job with {job_board} authentication..."):
                                try:
                                    job_auth = get_job_auth()
                                    st.write("- 📱 Job auth instance created")
                                    
                                    # Use converted URL for fetching
                                    fetch_url = convert_linkedin_url(job_url) if "linkedin.com" in job_url else job_url
                                    st.write(f"- 🔗 Fetching URL: {fetch_url}")
                                    
                                    authenticated_content = job_auth.fetch_job_with_auth(fetch_url, job_board)
                                    st.write(f"- 📥 Fetch completed, content type: {type(authenticated_content)}")
                                    
                                    if authenticated_content:
                                        content_length = len(authenticated_content)
                                        st.write(f"- 📊 Content length: {content_length} characters")
                                        
                                        # More generous content validation
                                        if content_length > 50:
                                            job_description = authenticated_content
                                            
                                            # Success feedback based on content quality
                                            if content_length > 500:
                                                st.success("🎉 Excellent! Full job description fetched with authentication!")
                                            elif content_length > 200:
                                                st.success("✅ Good! Job content fetched with authentication!")
                                            else:
                                                st.success("✅ Job description fetched (partial content)")
                                            
                                            st.info(f"📊 Final content length: {content_length} characters")
                                            
                                            # Show preview
                                            with st.expander("👀 Preview Authenticated Content"):
                                                st.text_area("Authenticated Content", authenticated_content[:500] + "..." if len(authenticated_content) > 500 else authenticated_content, height=150, disabled=True)
                                            
                                            # Save to session state and rerun
                                            st.session_state.fetched_job_description = authenticated_content
                                            st.write("- ✅ Content saved to session state")
                                            
                                            # Show next steps
                                            st.info("🚀 **Next Step**: Upload your resume and click 'TAILOR RESUME NOW'")
                                            st.balloons()
                                            st.rerun()
                                        else:
                                            st.warning(f"⚠️ Content fetched but very brief ({content_length} chars)")
                                            st.text_area("Brief Content", authenticated_content, height=100, disabled=True)
                                            st.info("Try refreshing the page or check if the job posting is still active")
                                    else:
                                        st.error("❌ No content returned from fetch")
                                        st.write("- 📝 Possible causes:")
                                        st.write("  • Job posting may have expired")
                                        st.write("  • Authentication session may have expired")
                                        st.write("  • LinkedIn may have changed their page structure")
                                        st.info("💡 Try logging out and back in, or paste the job description manually")
                                        
                                except Exception as e:
                                    st.error(f"❌ Exception during fetch: {str(e)}")
                                    st.write(f"- 🔧 Error type: {type(e).__name__}")
                                    
                                    # Provide helpful troubleshooting
                                    if "timeout" in str(e).lower():
                                        st.info("💡 **Timeout Issue**: Page took too long to load. Try again.")
                                    elif "element" in str(e).lower():
                                        st.info("💡 **Page Structure Issue**: LinkedIn may have updated their layout.")
                                    else:
                                        st.info("💡 **General Issue**: Try logging out/in or paste job description manually.")
                                    
                                    with st.expander("🔧 Technical Details"):
                                        import traceback
                                        st.code(traceback.format_exc())
                    else:
                        if job_board == "linkedin":
                            st.warning("⚠️ LinkedIn URLs require login access. Use authenticated fetch or login in sidebar.")
                            if st.button("🔓 Try Basic Fetch (Limited)", key="basic_linkedin"):
                                st.info("⚠️ LinkedIn blocks most basic requests. Consider logging in for better results.")
                                basic_content = fetch_job_description_basic(job_url)
                                if basic_content and len(basic_content) > 100:
                                    job_description = basic_content
                                    st.success("✅ Basic fetch successful!")
                                    st.session_state.fetched_job_description = basic_content
                                    st.rerun()
                                else:
                                    st.error("🔐 Please login to LinkedIn first (see sidebar)")
                                    st.info("👆 Use the LinkedIn Login section in the sidebar to authenticate")
                        
                        elif job_board == "indeed":
                            if st.button(f"🔓 Try Basic Fetch from {job_board.title()}", key=f"basic_{job_board}"):
                                basic_content = fetch_job_description_basic(job_url)
                                if basic_content and len(basic_content) > 100:
                                    job_description = basic_content
                                    st.success("✅ Basic fetch successful!")
                                    st.session_state.fetched_job_description = basic_content
                                    st.rerun()
                                else:
                                    st.error("🔐 Please login to Indeed first (see sidebar)")
                                    st.info("👆 Use the Indeed Login section in the sidebar to authenticate")
                        
                        elif job_board == "glassdoor":
                            if st.button(f"🔓 Try Basic Fetch from {job_board.title()}", key=f"basic_{job_board}"):
                                basic_content = fetch_job_description_basic(job_url)
                                if basic_content and len(basic_content) > 100:
                                    job_description = basic_content
                                    st.success("✅ Basic fetch successful!")
                                    st.session_state.fetched_job_description = basic_content
                                    st.rerun()
                                else:
                                    st.error("🔐 Please login to Glassdoor first (see sidebar)")
                                    st.info("👆 Use the Glassdoor Login section in the sidebar to authenticate")
                
                else:
                    # Generic job board
                    if st.button("📥 Fetch Job Description"):
                        job_description = fetch_job_description_basic(job_url)
                        if job_description:
                            st.success("✅ Job description fetched!")
                            st.session_state.fetched_job_description = job_description
                            st.rerun()
            else:
                # No job_auth available, use basic fetch
                if st.button("📥 Fetch Job Description (Basic)"):
                    job_description = fetch_job_description_basic(job_url)
                    if job_description:
                        st.success("✅ Job description fetched!")
                        st.session_state.fetched_job_description = job_description
                        st.rerun()
        
        elif job_url and not validate_url(job_url):
            st.error("❌ Please enter a valid URL")
        
        # Option 2: Manual input
        st.markdown("**OR**")
        
        # Show current job description if fetched with quality analysis
        current_job_value = ""
        if job_description:
            st.info("📄 **Job description loaded from URL fetch above**")
            
            # Quick quality check for preview
            content = job_description.lower()
            job_indicators = ["responsibilities", "requirements", "qualifications", "experience", "skills"]
            indicator_count = sum(1 for indicator in job_indicators if indicator in content)
            
            quality_status = "Good" if indicator_count >= 3 else "Poor" if indicator_count <= 1 else "Fair"
            quality_color = "🟢" if quality_status == "Good" else "🟡" if quality_status == "Fair" else "🔴"
            
            with st.expander(f"👀 View Current Job Description ({quality_color} {quality_status} Quality)"):
                st.text_area("Current Job Description", job_description, height=150, disabled=True)
                st.caption(f"Content Analysis: {len(job_description)} chars, {indicator_count} job indicators found")
                
                if quality_status == "Poor":
                    st.warning("⚠️ **Low Quality Content Detected** - Consider copying the job description manually for better results")
                elif quality_status == "Fair": 
                    st.info("ℹ️ **Moderate Quality** - Content may be incomplete, manual copy recommended")
        
        manual_job_description = st.text_area(
            "Paste Job Description (will override fetched content)",
            placeholder="Copy and paste the job posting here...",
            height=200,
            value=current_job_value,
            help="This will replace any job description fetched from URL above"
        )
        
        # Manual input takes precedence over fetched content only if user actually types something
        if manual_job_description.strip() and len(manual_job_description.strip()) > 10:
            st.info("📝 Using manual job description (overriding fetched content)")
            job_description = manual_job_description.strip()
            # Note: Keep fetched_job_description in session for reference, don't delete it
        elif job_description:
            st.info("🔗 Using job description fetched from URL")
        
        # Ensure we have the final job description for validation
        final_job_description = job_description
    
    with col2:
        st.header("📄 Your Resume")
        
        # File upload with multiple format support
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=['txt', 'pdf', 'docx', 'md'],
            help="Supported formats: TXT, PDF, DOCX, Markdown"
        )
        
        resume_text = ""
        if uploaded_file is not None:
            # Process different file types
            if uploaded_file.type == "text/plain" or uploaded_file.name.endswith('.txt'):
                resume_text = str(uploaded_file.read(), "utf-8")
                st.success("✅ Text file loaded successfully!")
                
            elif uploaded_file.type == "application/pdf" or uploaded_file.name.endswith('.pdf'):
                resume_text = extract_text_from_pdf(uploaded_file)
                if resume_text:
                    st.success("✅ PDF file processed successfully!")
                else:
                    st.error("❌ Failed to extract text from PDF")
                    
            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or uploaded_file.name.endswith('.docx'):
                resume_text = extract_text_from_docx(uploaded_file)
                if resume_text:
                    st.success("✅ DOCX file processed successfully!")
                else:
                    st.error("❌ Failed to extract text from DOCX")
                    
            elif uploaded_file.name.endswith('.md'):
                resume_text = str(uploaded_file.read(), "utf-8")
                st.success("✅ Markdown file loaded successfully!")
        
        # Manual input option
        if not resume_text:
            st.markdown("**OR**")
            resume_text = st.text_area(
                "Paste your resume text",
                placeholder="Copy and paste your current resume here...",
                height=300
            )
    
    # Content Status Section
    st.markdown("---")
    st.subheader("📊 Content Status")
    
    status_col1, status_col2 = st.columns([1, 1])
    
    with status_col1:
        # Use the final job description for status
        final_job_for_status = ""
        if 'fetched_job_description' in st.session_state and st.session_state.fetched_job_description:
            final_job_for_status = st.session_state.fetched_job_description
        elif job_description:
            final_job_for_status = job_description
            
        job_status = "✅ Ready" if final_job_for_status and len(final_job_for_status.strip()) > 20 else "❌ Missing"
        st.metric("Job Description", job_status, f"{len(final_job_for_status) if final_job_for_status else 0} characters")
        
    with status_col2:
        resume_status = "✅ Ready" if resume_text and len(resume_text.strip()) > 50 else "❌ Missing"  
        st.metric("Resume", resume_status, f"{len(resume_text) if resume_text else 0} characters")
    
    # Tailoring section
    st.markdown("---")
    col3, col4 = st.columns([1, 1])
    
    with col3:
        st.header("⚙️ Tailoring Options")
        
        # Tailoring method selection
        method = st.selectbox(
            "Choose tailoring method:",
            ["Direct OpenAI (Recommended)", "CrewAI Multi-Agent"]
        )
        
        # Aggressiveness level
        aggressiveness = st.slider(
            "Tailoring Intensity",
            min_value=1,
            max_value=10,
            value=8,
            help="Higher values = more aggressive tailoring"
        )
        
        # Additional options
        st.subheader("🎛️ Advanced Options")
        include_keywords = st.checkbox("Emphasize job keywords", value=True)
        optimize_ats = st.checkbox("Optimize for ATS systems", value=True)
        preserve_format = st.checkbox("Preserve original formatting", value=True)
        
    with col4:
        st.header("🚀 Generate Tailored Resume")
        
        if st.button("🎯 TAILOR RESUME NOW", type="primary", use_container_width=True):
            # Use the final job description we determined above
            has_job_description = bool(final_job_description and final_job_description.strip() and len(final_job_description.strip()) > 10)
            has_resume = bool(resume_text and resume_text.strip() and len(resume_text.strip()) > 20)
            
            # Debug information
            st.write("🔍 **Validation Check:**")
            st.write(f"- Job Description: {'✅ Provided' if has_job_description else '❌ Missing'} ({len(final_job_description) if final_job_description else 0} chars)")
            st.write(f"- Resume Text: {'✅ Provided' if has_resume else '❌ Missing'} ({len(resume_text) if resume_text else 0} chars)")
            
            # Session state debugging
            st.write("🗂️ **Session State Check:**")
            st.write(f"- Fetched Job in Session: {'✅ Yes' if 'fetched_job_description' in st.session_state and st.session_state.fetched_job_description else '❌ No'}")
            if 'fetched_job_description' in st.session_state and st.session_state.fetched_job_description:
                st.write(f"- Session Content Length: {len(st.session_state.fetched_job_description)} chars")
            
            if not has_job_description:
                st.error("❌ **Job Description Required**")
                st.info("📋 Please either:")
                st.info("   1. Enter a job URL and click 'Fetch' to get the description, OR")
                st.info("   2. Copy and paste the job description in the text area below")
                if 'fetched_job_description' in st.session_state:
                    st.warning("⚠️ Found fetched content in session but it may be too short or empty")
            elif not has_resume:
                st.error("❌ **Resume Required**") 
                st.info("📄 Please either:")
                st.info("   1. Upload your resume file (PDF, DOCX, TXT, MD), OR")
                st.info("   2. Copy and paste your resume text")
            else:
                # Both requirements met - proceed with tailoring
                st.success("🎯 **Ready to tailor!** Both job description and resume are loaded.")
                
                with st.spinner("🔧 Tailoring your resume..."):
                    try:
                        if method == "Direct OpenAI (Recommended)":
                            tailored_resume = tailor_resume_with_openai(
                                resume_text, 
                                final_job_description,
                                aggressiveness_level=aggressiveness,
                                include_keywords=include_keywords,
                                optimize_ats=optimize_ats
                            )
                        else:
                            # CrewAI method (existing functionality)
                            from crewai_tailoring import tailor_resume_crewai
                            tailored_resume = tailor_resume_crewai(resume_text, final_job_description)
                        
                        if tailored_resume:
                            st.success("✅ Resume tailored successfully!")
                            
                            # Show results
                            st.subheader("📋 Tailored Resume")
                            st.text_area(
                                "Your Tailored Resume",
                                tailored_resume,
                                height=400
                            )
                            
                            # Download button
                            st.download_button(
                                label="📥 Download Tailored Resume",
                                data=tailored_resume,
                                file_name=f"tailored_resume_{job_board if 'job_board' in locals() else 'generic'}.txt",
                                mime="text/plain"
                            )
                            
                            # Show keyword analysis
                            keywords = extract_job_keywords(final_job_description)
                            if keywords:
                                with st.expander("🔍 Extracted Keywords"):
                                    st.write(", ".join(keywords))
                        else:
                            st.error("❌ Failed to tailor resume. Please try again.")
                            
                    except Exception as e:
                        st.error(f"❌ Error during tailoring: {str(e)}")
                        st.info("💡 Try adjusting the intensity level or check your OpenAI API key")

    # Sidebar
    st.sidebar.title("🎯 Resume Tailor Pro")
    st.sidebar.markdown("""
    **Transform your resume to match any job!**
    
    **Supported Platforms:**
    - LinkedIn (with authentication)
    - Indeed 
    - Glassdoor
    - Any public job board
    
    ### 💡 **Tips:**
    - **LinkedIn URLs**: App auto-converts collection/search URLs to direct job URLs
    - **Login first**: Authentication enables access to full job descriptions
    - **URL formats**: Direct job links work best (e.g., `/jobs/view/12345`)
    - **Review output**: Always check and adjust the tailored resume
    - **Multiple versions**: Save different versions for different job types
    
    ### 🔧 **Troubleshooting:**
    **"Without specific details" error?**
    - Job URL may have fetched incomplete content
    - Copy job description manually for best results
    - Check content quality indicator above preview
    - Login to job board first, then try fetching
    """)
    
    # Job Board Authentication Section
    if JOB_AUTH_AVAILABLE:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 🔐 **Job Board Login**")
        
        linkedin_status = "✅ Logged In" if st.session_state.get('linkedin_logged_in') else "❌ Not Logged In"
        indeed_status = "✅ Logged In" if st.session_state.get('indeed_logged_in') else "❌ Not Logged In"
        glassdoor_status = "✅ Logged In" if st.session_state.get('glassdoor_logged_in') else "❌ Not Logged In"
        
        st.sidebar.markdown(f"""
        **Current Status:**
        - LinkedIn: {linkedin_status}
        - Indeed: {indeed_status}
        - Glassdoor: {glassdoor_status}
        """)
        
        # LinkedIn Login
        with st.sidebar.expander("🔗 LinkedIn Login"):
            if st.button("🔐 Login to LinkedIn", key="linkedin_login"):
                with st.spinner("Opening LinkedIn login..."):
                    try:
                        job_auth = get_job_auth()
                        if job_auth.login_to_linkedin():
                            st.session_state.linkedin_logged_in = True
                            st.success("✅ LinkedIn login successful!")
                            st.rerun()
                        else:
                            st.error("❌ LinkedIn login failed")
                    except Exception as e:
                        st.error(f"❌ Login error: {str(e)}")
            
            if st.session_state.get('linkedin_logged_in'):
                if st.button("🚪 Logout LinkedIn", key="linkedin_logout"):
                    st.session_state.linkedin_logged_in = False
                    st.success("✅ Logged out of LinkedIn")
                    st.rerun()
        
        # Indeed Login
        with st.sidebar.expander("📋 Indeed Login"):
            if st.button("🔐 Login to Indeed", key="indeed_login"):
                with st.spinner("Opening Indeed login..."):
                    try:
                        job_auth = get_job_auth()
                        if job_auth.login_to_indeed():
                            st.session_state.indeed_logged_in = True
                            st.success("✅ Indeed login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Indeed login failed")
                    except Exception as e:
                        st.error(f"❌ Login error: {str(e)}")
            
            if st.session_state.get('indeed_logged_in'):
                if st.button("🚪 Logout Indeed", key="indeed_logout"):
                    st.session_state.indeed_logged_in = False
                    st.success("✅ Logged out of Indeed")
                    st.rerun()
        
        # Glassdoor Login  
        with st.sidebar.expander("💼 Glassdoor Login"):
            if st.button("🔐 Login to Glassdoor", key="glassdoor_login"):
                with st.spinner("Opening Glassdoor login..."):
                    try:
                        job_auth = get_job_auth()
                        if job_auth.login_to_glassdoor():
                            st.session_state.glassdoor_logged_in = True
                            st.success("✅ Glassdoor login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Glassdoor login failed")
                    except Exception as e:
                        st.error(f"❌ Login error: {str(e)}")
            
            if st.session_state.get('glassdoor_logged_in'):
                if st.button("🚪 Logout Glassdoor", key="glassdoor_logout"):
                    st.session_state.glassdoor_logged_in = False
                    st.success("✅ Logged out of Glassdoor")
                    st.rerun()
        
        # Global logout
        if st.sidebar.button("🚪 Logout from All"):
            clear_auth_session()
            st.session_state.clear()
            st.success("✅ Logged out from all platforms!")
    
    st.sidebar.markdown("---")
    
    # Clear session button
    if st.sidebar.button("🧹 Clear Session"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

if __name__ == "__main__":
    main()