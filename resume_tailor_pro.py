#!/usr/bin/env python3
"""
Simplified Streamlit App with Direct Resume Tailoring
Uses OpenAI API directly instead of CrewAI for reliable results
"""

import streamlit as st
import os
from direct_tailoring import tailor_resume_with_openai, extract_job_keywords
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv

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

def fetch_job_description_from_url(url):
    """Try to fetch job description from URL"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.text[:5000]  # Limit to first 5000 chars
        else:
            return None
    except:
        return None

def main():
    st.title("🎯 Resume Tailor Pro")
    st.markdown("**Aggressive AI-powered resume tailoring that actually works**")
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("❌ OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
        return
    
    st.markdown("---")
    
    # Two columns for input
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📄 Your Resume")
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=['txt', 'md'],
            help="Currently supports text and markdown files"
        )
        
        resume_text = ""
        if uploaded_file:
            resume_text = str(uploaded_file.read(), "utf-8")
            st.success(f"✅ Resume loaded ({len(resume_text)} characters)")
            
            with st.expander("👀 Preview Resume"):
                st.text_area("Your Resume", resume_text, height=200, disabled=True)
    
    with col2:
        st.markdown("### 💼 Job Details")
        
        # Option 1: URL
        job_url = st.text_input(
            "Job Posting URL (optional)",
            placeholder="https://company.com/careers/job-posting"
        )
        
        # Option 2: Direct paste
        job_description = st.text_area(
            "OR paste job description directly",
            height=200,
            placeholder="Paste the complete job posting here..."
        )
        
        # Auto-fetch from URL if provided
        if job_url and validate_url(job_url) and not job_description:
            if st.button("🔍 Fetch Job Description"):
                with st.spinner("Fetching job description..."):
                    fetched_content = fetch_job_description_from_url(job_url)
                    if fetched_content:
                        job_description = fetched_content
                        st.success("✅ Job description fetched!")
                    else:
                        st.warning("⚠️ Could not fetch job description. Please paste it manually.")
    
    # Generate button
    st.markdown("---")
    
    if st.button("🚀 **TAILOR RESUME NOW**", type="primary", use_container_width=True):
        if not resume_text:
            st.error("❌ Please upload your resume first")
        elif not job_description:
            st.error("❌ Please provide job description (URL or paste directly)")
        else:
            with st.spinner("🔄 AI is aggressively tailoring your resume..."):
                
                # Show job analysis
                st.markdown("### 🔍 **Job Analysis**")
                job_analysis = extract_job_keywords(job_description)
                
                col_analysis1, col_analysis2 = st.columns(2)
                with col_analysis1:
                    st.markdown("**🔧 Technical Keywords Found:**")
                    if job_analysis['tech_keywords']:
                        for keyword in job_analysis['tech_keywords'][:10]:
                            st.markdown(f"• {keyword}")
                    else:
                        st.info("No specific technical keywords detected")
                
                with col_analysis2:
                    st.markdown("**⚡ Action Verbs to Use:**")
                    if job_analysis['action_verbs']:
                        for verb in job_analysis['action_verbs'][:8]:
                            st.markdown(f"• {verb}")
                    else:
                        st.info("No specific action verbs detected")
                
                # Perform tailoring
                tailored_resume = tailor_resume_with_openai(resume_text, job_description)
                
                if tailored_resume.startswith("Error"):
                    st.error(f"❌ {tailored_resume}")
                else:
                    # Success display
                    st.balloons()
                    st.success("🎉 **RESUME SUCCESSFULLY TAILORED!** 🎉")
                    
                    # Highlight what was done
                    st.markdown("""
                    <div style="background-color: #e8f5e8; padding: 15px; border-radius: 10px; margin: 10px 0;">
                    <h4 style="color: #2d5a2d; margin: 0;">✅ Transformation Complete!</h4>
                    <p style="margin: 5px 0; color: #2d5a2d;">
                    • Professional Summary rewritten with job-specific keywords<br>
                    • Technical Skills updated to match job requirements<br>
                    • Work Experience completely rewritten using job posting language<br>
                    • Resume structure optimized for this specific role
                    </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Results section
                    st.markdown("### 🎯 **YOUR TAILORED RESUME**")
                    
                    # Download button
                    st.download_button(
                        "📥 **Download Tailored Resume**",
                        data=tailored_resume,
                        file_name="tailored_resume.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
                    
                    # Display the result
                    st.markdown("#### ✨ **Complete Tailored Resume:**")
                    st.markdown(tailored_resume)
                    
                    # Comparison
                    st.markdown("### 📊 **Before vs After Comparison**")
                    
                    col_before, col_after = st.columns(2)
                    
                    with col_before:
                        st.markdown("**📋 Original Resume**")
                        st.text_area("Original", resume_text, height=400, disabled=True)
                    
                    with col_after:
                        st.markdown("**🎯 Tailored Resume**")
                        st.text_area("Tailored", tailored_resume, height=400, disabled=True)
                    
                    # Save for future reference
                    with open("tailored_resume.md", "w") as f:
                        f.write(tailored_resume)
                    
                    # Metrics
                    original_words = len(resume_text.split())
                    tailored_words = len(tailored_resume.split())
                    
                    st.markdown("### 📈 **Tailoring Metrics**")
                    metric_col1, metric_col2, metric_col3 = st.columns(3)
                    
                    with metric_col1:
                        st.metric("Word Count", tailored_words, delta=tailored_words - original_words)
                    
                    with metric_col2:
                        keywords_used = len([k for k in job_analysis['tech_keywords'] if k.lower() in tailored_resume.lower()])
                        st.metric("Keywords Integrated", keywords_used, delta=f"{len(job_analysis['tech_keywords'])} available")
                    
                    with metric_col3:
                        st.metric("Transformation", "Complete", delta="✅ Success")

    # Sidebar
    st.sidebar.title("🎯 Resume Tailor Pro")
    st.sidebar.markdown("""
    ### 🚀 **How it works:**
    
    1. **Upload** your current resume (txt/md format)
    2. **Provide** job description (URL or paste)
    3. **Generate** aggressively tailored resume
    4. **Download** your customized resume
    
    ### ⚡ **Key Features:**
    - Direct OpenAI API integration
    - Aggressive keyword optimization
    - Complete content rewriting
    - Job-specific language adaptation
    
    ### 💡 **Tips:**
    - Use specific job postings for best results
    - Review and adjust the output as needed
    - Save different versions for different roles
    """)
    
    # Clear session button
    if st.sidebar.button("🧹 Clear Session"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

if __name__ == "__main__":
    main()