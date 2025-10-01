import streamlit as st
import os
from dotenv import load_dotenv
import logging
import datetime
from crewai import Agent, Task, Crew
from crewai_tools import SerperDevTool, ScrapeWebsiteTool, FileReadTool, MDXSearchTool
from utils import get_openai_api_key, get_serper_api_key
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import json
import time
import datetime
import uuid
from pathlib import Path

# Import interview practice modules (with error handling)
try:
    from interview_manager import InterviewPracticeManager
    from interview_analytics import render_session_analytics, render_feedback_summary, render_progress_tracking, render_comparison_analytics
except ImportError as e:
    st.error(f"Interview practice modules not available: {e}")
    InterviewPracticeManager = None

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Set API keys
openai_api_key = get_openai_api_key()
os.environ["SERPER_API_KEY"] = get_serper_api_key()

# Page configuration
st.set_page_config(
    page_title="AI Job Application Tailor",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for slick styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        line-height: 1.2;
    }

    .subtitle {
        font-size: 1.1rem;
        color: #64748b;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }

    /* Card Styles */
    .card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        border: 1px solid #e2e8f0;
        transition: all 0.3s ease;
    }

    .card:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        transform: translateY(-2px);
    }

    .card-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Input Method Selection */
    .input-method-selector {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .input-method-btn {
        flex: 1;
        padding: 1rem;
        border: 2px solid #e2e8f0;
        border-radius: 8px;
        background: white;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
        font-weight: 500;
    }

    .input-method-btn:hover {
        border-color: #667eea;
        background: #f8fafc;
    }

    .input-method-btn.selected {
        border-color: #667eea;
        background: #667eea;
        color: white;
    }

    /* Button Styles */
    .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px -1px rgba(102, 126, 234, 0.3);
    }

    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px -3px rgba(102, 126, 234, 0.4);
    }

    .btn-primary:disabled {
        opacity: 0.6;
        cursor: not-allowed;
        transform: none;
    }

    /* Success/Error Messages */
    .alert {
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 500;
    }

    .alert-success {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: 1px solid #059669;
    }

    .alert-error {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        border: 1px solid #dc2626;
    }

    .alert-info {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: 1px solid #2563eb;
    }

    /* Progress Indicator */
    .progress-container {
        margin: 2rem 0;
        text-align: center;
    }

    .progress-text {
        color: #667eea;
        font-weight: 600;
        margin-bottom: 1rem;
    }

    /* Step Progress Indicator */
    .step-indicator {
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 2rem 0;
        padding: 1rem;
    }

    .step {
        display: flex;
        align-items: center;
        position: relative;
    }

    .step-circle {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: #e2e8f0;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        color: #64748b;
        transition: all 0.3s ease;
    }

    .step-circle.active {
        background: #667eea;
        color: white;
    }

    .step-circle.completed {
        background: #10b981;
        color: white;
    }

    .step-line {
        width: 80px;
        height: 2px;
        background: #e2e8f0;
        margin: 0 1rem;
    }

    .step-line.completed {
        background: #10b981;
    }

    .step-label {
        position: absolute;
        top: 50px;
        left: 50%;
        transform: translateX(-50%);
        font-size: 0.875rem;
        font-weight: 500;
        color: #64748b;
        white-space: nowrap;
    }

    /* Tooltip Styles */
    .tooltip-container {
        position: relative;
        display: inline-block;
    }

    .tooltip {
        visibility: hidden;
        width: 220px;
        background-color: #1e293b;
        color: white;
        text-align: center;
        border-radius: 6px;
        padding: 8px;
        position: absolute;
        z-index: 1000;
        bottom: 125%;
        left: 50%;
        margin-left: -110px;
        opacity: 0;
        transition: opacity 0.3s;
        font-size: 0.875rem;
        line-height: 1.4;
    }

    .tooltip::after {
        content: "";
        position: absolute;
        top: 100%;
        left: 50%;
        margin-left: -5px;
        border-width: 5px;
        border-style: solid;
        border-color: #1e293b transparent transparent transparent;
    }

    .tooltip-container:hover .tooltip {
        visibility: visible;
        opacity: 1;
    }

    /* Enhanced Card Styles */
    .feature-card {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.3s ease;
        position: relative;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 20px -8px rgba(102, 126, 234, 0.2);
        border-color: #667eea;
    }

    .feature-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
        display: block;
    }

    /* Status Indicators */
    .status-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.375rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 500;
        margin-left: 0.5rem;
    }

    .status-badge.pending {
        background: #fef3c7;
        color: #92400e;
    }

    .status-badge.completed {
        background: #d1fae5;
        color: #065f46;
    }

    .status-badge.error {
        background: #fee2e2;
        color: #991b1b;
    }

    /* File Upload Enhancement */
    .upload-zone {
        border: 2px dashed #d1d5db;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
        background: #f9fafb;
    }

    .upload-zone:hover {
        border-color: #667eea;
        background: #f0f9ff;
    }

    .upload-zone.dragover {
        border-color: #667eea;
        background: #eff6ff;
    }

    /* Loading States */
    .skeleton {
        background: linear-gradient(90deg, #f0f0f0 25%, transparent 37%, #f0f0f0 63%);
        background-size: 400% 100%;
        animation: skeleton 1.4s ease-in-out infinite;
        border-radius: 4px;
    }

    @keyframes skeleton {
        0% {
            background-position: 100% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }

    /* Toast Notifications */
    .toast {
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        border-radius: 8px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
        padding: 1rem 1.5rem;
        border-left: 4px solid #10b981;
        z-index: 1000;
        animation: slideIn 0.3s ease;
    }

    @keyframes slideIn {
        from {
            transform: translateX(100%);
        }
        to {
            transform: translateX(0);
        }
    }

    /* Examples and Help Text */
    .help-text {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        font-size: 0.875rem;
        color: #475569;
    }

    .example-text {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 6px;
        padding: 0.5rem;
        margin: 0.25rem 0;
        font-size: 0.875rem;
        color: #166534;
        font-family: monospace;
    }

    /* Result Sections */
    .result-section {
        background: #f8fafc;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }

    .result-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }

    .result-content {
        background: white;
        border-radius: 8px;
        padding: 1.5rem;
        border: 1px solid #e2e8f0;
        white-space: pre-wrap;
        font-family: 'Inter', monospace;
        font-size: 0.9rem;
        line-height: 1.6;
    }

    /* Sidebar */
    .sidebar-content {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .sidebar-section {
        margin-bottom: 2rem;
    }

    .sidebar-section h4 {
        color: #374151;
        font-weight: 600;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* File Upload Styling */
    .uploaded-file {
        background: #f0f9ff;
        border: 1px solid #0ea5e9;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.9rem;
        color: #0c4a6e;
    }

    /* Enhanced Mobile Responsiveness */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }

        .input-method-selector {
            flex-direction: column;
        }

        .card {
            padding: 1rem;
            margin: 0.5rem 0;
        }

        .step-indicator {
            flex-direction: column;
            gap: 1rem;
        }

        .step-line {
            width: 2px;
            height: 40px;
            margin: 0.5rem 0;
        }

        .step-label {
            position: static;
            transform: none;
            margin-top: 0.5rem;
        }

        .tooltip {
            width: 180px;
            margin-left: -90px;
        }

        .feature-card {
            padding: 1rem;
        }

        .upload-zone {
            padding: 1.5rem;
        }
    }

    @media (max-width: 480px) {
        .main-header {
            font-size: 1.75rem;
        }

        .card {
            padding: 0.75rem;
        }

        .step-circle {
            width: 32px;
            height: 32px;
            font-size: 0.875rem;
        }
    }

    /* Accessibility Improvements */
    .sr-only {
        position: absolute;
        width: 1px;
        height: 1px;
        padding: 0;
        margin: -1px;
        overflow: hidden;
        clip: rect(0, 0, 0, 0);
        white-space: nowrap;
        border: 0;
    }

    .focus-visible {
        outline: 2px solid #667eea;
        outline-offset: 2px;
    }

    /* High contrast mode support */
    @media (prefers-contrast: high) {
        .card {
            border: 2px solid #000;
        }

        .btn-primary {
            background: #000;
            color: #fff;
            border: 2px solid #000;
        }
    }

    /* Reduced motion support */
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Helper functions for enhanced UX
def show_step_indicator(current_step):
    """Display a visual progress indicator"""
    steps = [
        ("1", "Resume Upload", "📄"),
        ("2", "Job Details", "🎯"), 
        ("3", "Generate", "🚀"),
        ("4", "Review & Download", "📥")
    ]
    
    step_html = '<div class="step-indicator">'
    for i, (num, label, icon) in enumerate(steps):
        is_active = i == current_step
        is_completed = i < current_step
        
        circle_class = "step-circle"
        if is_completed:
            circle_class += " completed"
        elif is_active:
            circle_class += " active"
            
        line_class = "step-line"
        if is_completed:
            line_class += " completed"
            
        step_html += f'''
        <div class="step">
            <div class="{circle_class}">
                {"✓" if is_completed else (icon if is_active else num)}
            </div>
            <div class="step-label">{label}</div>
        '''
        
        if i < len(steps) - 1:
            step_html += f'</div><div class="{line_class}"></div>'
        else:
            step_html += '</div>'
    
    step_html += '</div>'
    st.markdown(step_html, unsafe_allow_html=True)

def show_tooltip(text, tooltip_text):
    """Display text with a tooltip"""
    return f'''
    <div class="tooltip-container">
        {text}
        <div class="tooltip">{tooltip_text}</div>
    </div>
    '''

def show_status_badge(status, text=""):
    """Display a status badge"""
    if text:
        return f'<span class="status-badge {status}">{text}</span>'
    else:
        status_text = {
            "pending": "Pending",
            "completed": "✓ Completed", 
            "error": "❌ Error"
        }
        return f'<span class="status-badge {status}">{status_text.get(status, "Unknown")}</span>'

def show_file_examples():
    """Display examples of good file formats and URLs"""
    with st.expander("💡 Examples & Guidelines"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Good Job URLs:**")
            st.markdown("""
            <div class="example-text">https://linkedin.com/jobs/view/123456789</div>
            <div class="example-text">https://company.com/careers/software-engineer</div>
            <div class="example-text">https://indeed.com/viewjob?jk=abcd1234</div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("**Supported Resume Formats:**")
            st.markdown("""
            <div class="help-text">
            • Text files (.txt) - up to 5MB<br>
            • Markdown files (.md) - up to 5MB<br>
            • Plain text format works best for AI processing
            </div>
            """, unsafe_allow_html=True)

def validate_file_upload(uploaded_file):
    """Validate uploaded file and provide feedback"""
    if uploaded_file is None:
        return False, "No file selected"
        
    # Check file size (5MB limit)
    if uploaded_file.size > 5 * 1024 * 1024:
        return False, "File size exceeds 5MB limit"
    
    # Check file type
    allowed_types = ['.txt', '.md']
    file_extension = '.' + uploaded_file.name.split('.')[-1].lower()
    
    if file_extension not in allowed_types:
        return False, f"Unsupported file type. Please use: {', '.join(allowed_types)}"
    
    return True, "File is valid"

def validate_job_url(url):
    """Validate job posting URL"""
    if not url or not url.strip():
        return False, "URL cannot be empty"
    
    if not url.startswith(('http://', 'https://')):
        return False, "URL must start with http:// or https://"
    
    # Basic URL validation
    import re
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    if not url_pattern.match(url):
        return False, "Please enter a valid URL"
    
    return True, "URL is valid"

def show_onboarding_help():
    """Show onboarding help for first-time users"""
    if 'first_visit' not in st.session_state:
        st.session_state.first_visit = True
        
    if st.session_state.get('first_visit', True):
        with st.expander("🚀 First time here? Let's get you started!", expanded=True):
            st.markdown("""
            ### How to use this AI Job Application Tailor:
            
            1. **📄 Upload Your Resume** - Start by uploading your current resume in .txt or .md format
            2. **🎯 Add Job Details** - Provide either a job posting URL or upload a job description
            3. **🚀 Generate Application** - Our AI will tailor your resume and create interview questions
            4. **📥 Download Results** - Get your customized resume, interview prep, and complete package
            
            **💡 Pro Tips:**
            - Use plain text resumes for best AI processing
            - Include complete job URLs for better analysis
            - Review generated content before using
            """)
            
            if st.button("Got it! Don't show this again"):
                st.session_state.first_visit = False
                st.experimental_rerun()

def create_crew(job_posting_url=None, job_description=None, resume_file_path='./fake_resume.md'):
    """Create the CrewAI crew for job application tailoring"""

    # Tools
    search_tool = SerperDevTool()
    scrape_tool = ScrapeWebsiteTool()
    read_resume = FileReadTool(file_path=resume_file_path)
    semantic_search_resume = MDXSearchTool(mdx=resume_file_path)

    # Agents
    researcher = Agent(
        role="Tech Job Researcher",
        goal="Make sure to do incredible research on job posting to help my team",
        tools=[scrape_tool, search_tool],
        verbose=True,
        backstory=(
            "As a Job Researcher, your prowess in navigating and extracting critical "
            "information from job postings is unmatched. Your skills help pinpoint the "
            "job requirements and company culture."
        )
    )

    profiler = Agent(
        role="Personal Profiler for Engineers",
        goal="Do incredible research on the candidate to help my team",
        tools=[scrape_tool, search_tool, read_resume, semantic_search_resume],
        verbose=True,
        backstory=(
            "As a Personal Profiler, you excel at learning everything there is to know "
            "about a candidate. Your insights help craft the perfect job application."
        )
    )

    resume_strategist = Agent(
        role="Resume Strategist for Engineers",
        goal="Find all the ways that the candidate's profile matches the job requirements",
        tools=[scrape_tool, search_tool, read_resume, semantic_search_resume],
        verbose=True,
        backstory=(
            "As a Resume Strategist, you excel at tailoring resumes to job descriptions. "
            "Your expertise ensures the candidate's profile shines through."
        )
    )

    interview_preparer = Agent(
        role="Engineering Interview Preparer",
        goal="Create interview questions and talking points based on the resume and job requirements",
        tools=[scrape_tool, search_tool, read_resume, semantic_search_resume],
        verbose=True,
        backstory=(
            "As an Interview Preparer, your role is crucial in anticipating the dynamics of interviews. "
            "With your ability to formulate key questions and talking points, you prepare candidates for success."
        )
    )

    # Tasks
    if job_posting_url:
        research_description = (
            f"Analyze the job posting URL provided ({job_posting_url}) to extract key skills, "
            "experiences, and qualifications required. Be incredibly precise, "
            "the job is in the tech industry."
        )
    elif job_description:
        research_description = (
            f"Analyze the provided job description to extract key skills, "
            f"experiences, and qualifications required. Job description: {job_description[:1000]}... "
            "Be incredibly precise, the job is in the tech industry."
        )
    else:
        raise ValueError("Either job_posting_url or job_description must be provided")

    research_task = Task(
        description=research_description,
        expected_output="A detailed analysis of the job posting.",
        agent=researcher,
        async_execution=False
    )

    profile_task = Task(
        description=(
            "Compile a detailed personal and professional profile using the GitHub (https://github.com/joaomdmoura) "
            "and Full LinkedIn profile (https://www.linkedin.com/in/joaomdmoura/). "
            "Use tools to gather information and compile a comprehensive profile."
        ),
        expected_output="A comprehensive profile of the candidate.",
        agent=profiler,
        async_execution=False
    )

    resume_strategy_task = Task(
        description=(
            "Using the profile and job requirements obtained from previous tasks, "
            "tailor the resume to highlight the most relevant areas. Be specific about "
            "the candidate's qualifications for this role."
        ),
        expected_output="A tailored resume content.",
        agent=resume_strategist,
        async_execution=False,
        output_file="tailored_resume.md"
    )

    interview_preparation_task = Task(
        description=(
            "Create a set of potential interview questions and talking points based on the "
            "tailored resume and job requirements. Utilize tools to generate relevant questions "
            "and discussion points. Make sure to use these question and talking points to help "
            "the candidate highlight the main points of the resume and how it matches the job posting."
        ),
        expected_output="A document containing key questions and talking points.",
        agent=interview_preparer,
        async_execution=False,
        output_file="interview_materials.md"
    )

    # Create crew
    crew = Crew(
        agents=[researcher, profiler, resume_strategist, interview_preparer],
        tasks=[research_task, profile_task, resume_strategy_task, interview_preparation_task],
        verbose=True
    )

    return crew

def main():
    # Sidebar navigation
    with st.sidebar:
        st.title("🎯 Features")
        app_mode = st.selectbox(
            "Choose Feature",
            ["🚀 Job Application Tailor", "🎤 Interview Practice", "📊 Progress Analytics"]
        )
    
    if app_mode == "🚀 Job Application Tailor":
        render_job_tailor_page()
    elif app_mode == "🎤 Interview Practice":
        render_interview_practice_page()
    elif app_mode == "📊 Progress Analytics":
        render_analytics_page()

def render_job_tailor_page():
    # Header
    st.markdown('<h1 class="main-header">🚀 AI Job Application Tailor</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Transform your job applications with AI-powered personalization</p>', unsafe_allow_html=True)

    # Show onboarding help for first-time users
    show_onboarding_help()

    # Initialize session state
    if 'input_method' not in st.session_state:
        st.session_state.input_method = "Job Posting URL"
    if 'job_url' not in st.session_state:
        st.session_state.job_url = ""
    if 'job_description' not in st.session_state:
        st.session_state.job_description = None
    if 'resume_file' not in st.session_state:
        st.session_state.resume_file = None
    if 'resume_path' not in st.session_state:
        st.session_state.resume_path = './fake_resume.md'
    if 'current_step' not in st.session_state:
        st.session_state.current_step = 0

    # Determine current step based on user progress
    current_step = 0
    if st.session_state.resume_file is not None or st.session_state.resume_path != './fake_resume.md':
        current_step = 1
    if ((st.session_state.input_method == "Job Posting URL" and st.session_state.job_url.strip()) or
        (st.session_state.input_method == "Upload Job Description" and st.session_state.job_description)):
        current_step = 2
    if st.session_state.get('application_generated', False):
        current_step = 3

    # Show progress indicator
    show_step_indicator(current_step)

    # Sidebar
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)

        # Resume Upload Section with Enhanced Validation
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        resume_status = show_status_badge("completed" if st.session_state.resume_file else "pending")
        st.markdown(f'<h4>📄 Your Resume {resume_status}</h4>', unsafe_allow_html=True)

        st.markdown("""
        <div class="upload-zone">
            <p><strong>Drag & drop or browse</strong></p>
            <p style="font-size: 0.875rem; color: #64748b;">Supported: .txt, .md (max 5MB)</p>
        </div>
        """, unsafe_allow_html=True)

        resume_file = st.file_uploader(
            "Choose your resume file",
            type=['txt', 'md'],
            help="Upload your resume in plain text or markdown format",
            key="resume_uploader",
            label_visibility="collapsed"
        )

        if resume_file is not None:
            # Validate the uploaded file
            is_valid, message = validate_file_upload(resume_file)
            
            if is_valid:
                try:
                    resume_content = resume_file.read().decode("utf-8")
                    resume_path = f"./uploaded_resume_{resume_file.name}"
                    with open(resume_path, "w", encoding="utf-8") as f:
                        f.write(resume_content)
                    st.session_state.resume_file = resume_file
                    st.session_state.resume_path = resume_path
                    
                    # Success feedback with file info
                    file_size = len(resume_content.encode('utf-8')) / 1024  # KB
                    word_count = len(resume_content.split())
                    
                    st.success(f"✅ **{resume_file.name}** uploaded successfully!")
                    st.markdown(f"""
                    <div class="help-text">
                    📊 **File Info:** {file_size:.1f} KB • {word_count:,} words<br>
                    🔍 **Preview:** {resume_content[:100]}...
                    </div>
                    """, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"❌ Error reading file: {str(e)}")
            else:
                st.error(f"❌ {message}")
        else:
            st.session_state.resume_path = './fake_resume.md'
            st.info("💡 Using default resume. Upload your own for better results!")

        st.markdown('</div>', unsafe_allow_html=True)

        # Process Overview
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown('<h4>🔄 How It Works</h4>', unsafe_allow_html=True)
        st.markdown("""
        1. **Upload Resume**: Add your resume for personalization
        2. **Choose Input**: Select job posting method
        3. **Generate**: AI creates tailored application
        4. **Review**: Get customized resume & interview prep
        """)
        st.markdown('</div>', unsafe_allow_html=True)

        # Technologies
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown('<h4>🛠️ Powered By</h4>', unsafe_allow_html=True)
        st.markdown("""
        - **CrewAI**: Multi-agent orchestration
        - **OpenAI GPT**: AI analysis & generation
        - **Serper**: Web search capabilities
        - **Streamlit**: Interactive UI
        """)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # Main Content
    col1, col2 = st.columns([2, 1])

    with col1:
        # Input Method Selection Card with Enhanced UX
        job_details_status = show_status_badge("completed" if ((st.session_state.input_method == "Job Posting URL" and st.session_state.job_url.strip()) or (st.session_state.input_method == "Upload Job Description" and st.session_state.job_description)) else "pending")
        
        st.markdown('<div class="feature-card">', unsafe_allow_html=True)
        st.markdown(f'<div class="card-header">🎯 Job Details {job_details_status}</div>', unsafe_allow_html=True)

        # Show examples and help
        show_file_examples()

        # Input method selector with improved styling
        st.markdown('<div class="input-method-selector">', unsafe_allow_html=True)

        col_a, col_b = st.columns(2)
        with col_a:
            url_selected = st.session_state.input_method == "Job Posting URL"
            button_style = "primary" if url_selected else "secondary"
            if st.button("🌐 Job Posting URL", key="url_method",
                        help="Analyze job posting directly from company website",
                        use_container_width=True,
                        type=button_style if url_selected else None):
                st.session_state.input_method = "Job Posting URL"

        with col_b:
            upload_selected = st.session_state.input_method == "Upload Job Description"
            button_style = "primary" if upload_selected else "secondary"
            if st.button("📄 Upload Job Description", key="upload_method",
                        help="Upload job description as text file",
                        use_container_width=True,
                        type=button_style if upload_selected else None):
                st.session_state.input_method = "Upload Job Description"

        st.markdown('</div>', unsafe_allow_html=True)

        # Show selected method with enhanced validation and feedback
        if st.session_state.input_method == "Job Posting URL":
            st.markdown('<div style="background: #f0f9ff; border: 2px solid #0ea5e9; border-radius: 8px; padding: 1rem; margin: 1rem 0;">', unsafe_allow_html=True)
            st.markdown("**🌐 Job Posting URL Selected**")
            
            job_url = st.text_input(
                "Enter the job posting URL:",
                placeholder="https://linkedin.com/jobs/view/123456789",
                value=st.session_state.job_url,
                help="Paste the complete URL from LinkedIn, Indeed, company career pages, etc."
            )
            
            # Real-time URL validation
            if job_url.strip():
                is_valid, message = validate_job_url(job_url)
                if is_valid:
                    st.success(f"✅ Valid URL detected")
                    st.session_state.job_url = job_url
                else:
                    st.error(f"❌ {message}")
                    
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="background: #f0fdf4; border: 2px solid #22c55e; border-radius: 8px; padding: 1rem; margin: 1rem 0;">', unsafe_allow_html=True)
            st.markdown("**📄 Job Description Upload Selected**")
            
            uploaded_file = st.file_uploader(
                "Upload job description:",
                type=['txt', 'md'],
                help="Plain text works best for AI analysis"
            )
            
            if uploaded_file is not None:
                # Validate file
                is_valid, message = validate_file_upload(uploaded_file)
                
                if is_valid:
                    try:
                        job_description = uploaded_file.read().decode("utf-8")
                        st.session_state.job_description = job_description
                        
                        # Show preview and stats
                        word_count = len(job_description.split())
                        char_count = len(job_description)
                        
                        st.success(f"✅ **{uploaded_file.name}** uploaded successfully!")
                        st.markdown(f"""
                        <div class="help-text">
                        📊 **Content:** {word_count:,} words • {char_count:,} characters<br>
                        🔍 **Preview:** {job_description[:150]}...
                        </div>
                        """, unsafe_allow_html=True)
                        
                    except Exception as e:
                        st.error(f"❌ Error reading file: {str(e)}")
                else:
                    st.error(f"❌ {message}")
                    
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Enhanced Generation Section
        st.markdown('<div class="feature-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-header">🚀 Generate Your Application</div>', unsafe_allow_html=True)
        
        # Pre-generation checklist
        resume_ready = st.session_state.resume_file is not None or st.session_state.resume_path != './fake_resume.md'
        job_ready = ((st.session_state.input_method == "Job Posting URL" and st.session_state.job_url.strip()) or
                    (st.session_state.input_method == "Upload Job Description" and st.session_state.job_description))
        
        col_check1, col_check2 = st.columns(2)
        with col_check1:
            resume_icon = "✅" if resume_ready else "⏳"
            st.markdown(f"{resume_icon} **Resume:** {'Ready' if resume_ready else 'Upload needed'}")
            
        with col_check2:
            job_icon = "✅" if job_ready else "⏳"
            st.markdown(f"{job_icon} **Job Details:** {'Ready' if job_ready else 'Input needed'}")

        can_generate = resume_ready and job_ready
        
        # Enhanced generate button with better feedback
        if not can_generate:
            st.markdown("""
            <div class="help-text">
            📝 Complete the steps above to generate your tailored application
            </div>
            """, unsafe_allow_html=True)
            
        generate_button = st.button(
            "🚀 Generate Tailored Application" if can_generate else "⏳ Complete Requirements First",
            type="primary" if can_generate else "secondary",
            use_container_width=True,
            disabled=not can_generate,
            help="Generate AI-tailored resume and interview preparation materials"
        )

        if generate_button:
            if not can_generate:
                st.error("⚠️ Please complete all requirements above first!")
            else:
                # Enhanced progress feedback
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    status_text.text("🔍 Analyzing job requirements...")
                    progress_bar.progress(20)
                    time.sleep(1)
                    
                    status_text.text("📋 Processing your resume...")
                    progress_bar.progress(40)
                    
                    crew = create_crew(
                        st.session_state.job_url if st.session_state.input_method == "Job Posting URL" else None,
                        st.session_state.job_description if st.session_state.input_method == "Upload Job Description" else None,
                        st.session_state.resume_path
                    )
                    
                    status_text.text("🤖 AI agents tailoring your application...")
                    progress_bar.progress(60)
                    
                    result = crew.kickoff()
                    
                    progress_bar.progress(90)
                    status_text.text("✨ Finalizing documents...")
                    time.sleep(1)
                    
                    progress_bar.progress(100)
                    status_text.text("🎉 Application generated successfully!")
                    
                    # Mark as generated for step indicator
                    st.session_state.application_generated = True
                    
                    # Success toast notification
                    st.success("🎉 **Success!** Your tailored application is ready for download.")
                    
                    # Clear progress indicators after a moment
                    time.sleep(2)
                    progress_bar.empty()
                    status_text.empty()

                except Exception as e:
                    progress_bar.progress(100)
                    status_text.text("❌ Error occurred")
                    st.error(f"❌ An error occurred: {str(e)}")
                    progress_bar.empty()
                    status_text.empty()

        st.markdown('</div>', unsafe_allow_html=True)

        # Results Section (only show if application was generated successfully)
        if st.session_state.get('application_generated', False):
            st.markdown('<div class="result-section">', unsafe_allow_html=True)
            st.markdown('<div class="result-header">📄 Tailored Resume <span style="float: right;">📥 Download</span></div>', unsafe_allow_html=True)

            try:
                with open("tailored_resume.md", "r", encoding="utf-8") as f:
                    resume_content = f.read()
                st.markdown('<div class="result-content">', unsafe_allow_html=True)
                st.markdown(resume_content)
                st.markdown('</div>', unsafe_allow_html=True)

                            # Enhanced Download Section with Both Options
                            col_dl1, col_dl2 = st.columns(2)
                            
                            with col_dl1:
                                st.download_button(
                                    label="� Download Resume",
                                    data=resume_content,
                                    file_name="tailored_resume.md",
                                    mime="text/markdown",
                                    use_container_width=True,
                                    key="resume_download_1"
                                )
                            
                            with col_dl2:
                                # Try to also provide interview materials download
                                try:
                                    with open("interview_materials.md", "r", encoding="utf-8") as f:
                                        interview_content_cross = f.read()
                                    st.download_button(
                                        label="🎤 Download Interview Q&A",
                                        data=interview_content_cross,
                                        file_name="interview_materials.md",
                                        mime="text/markdown",
                                        use_container_width=True,
                                        key="interview_download_cross_1"
                                    )
                                except FileNotFoundError:
                                    st.button("🎤 Interview Q&A (Not Ready)", disabled=True, use_container_width=True)
                                    
                        except FileNotFoundError:
                            st.error("❌ Resume file not found. Please check the application logs.")

                        st.markdown('</div>', unsafe_allow_html=True)

                        # Interview Materials Section
                        st.markdown('<div class="result-section">', unsafe_allow_html=True)
                        st.markdown('<div class="result-header">� Interview Preparation <span style="float: right;">📥 Download</span></div>', unsafe_allow_html=True)

                        try:
                            with open("interview_materials.md", "r", encoding="utf-8") as f:
                                interview_content = f.read()
                            st.markdown('<div class="result-content">', unsafe_allow_html=True)
                            st.markdown(interview_content)
                            st.markdown('</div>', unsafe_allow_html=True)

                            # Enhanced Download Section with Both Options
                            col_dl3, col_dl4 = st.columns(2)
                            
                            with col_dl3:
                                st.download_button(
                                    label="🎤 Download Interview Q&A",
                                    data=interview_content,
                                    file_name="interview_materials.md",
                                    mime="text/markdown",
                                    use_container_width=True,
                                    key="interview_download_2"
                                )
                            
                            with col_dl4:
                                # Try to also provide resume download
                                try:
                                    with open("tailored_resume.md", "r", encoding="utf-8") as f:
                                        resume_content_cross = f.read()
                                    st.download_button(
                                        label="📄 Download Resume",
                                        data=resume_content_cross,
                                        file_name="tailored_resume.md",
                                        mime="text/markdown",
                                        use_container_width=True,
                                        key="resume_download_cross_2"
                                    )
                                except FileNotFoundError:
                                    st.button("📄 Resume (Not Ready)", disabled=True, use_container_width=True)
                                    
                        except FileNotFoundError:
                            st.error("❌ Interview materials file not found. Please check the application logs.")

                        st.markdown('</div>', unsafe_allow_html=True)

                        # Combined Download Section
                        st.markdown('<div class="result-section" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; margin-top: 20px;">', unsafe_allow_html=True)
                        st.markdown('<div class="result-header" style="color: white;">📦 Complete Package Downloads</div>', unsafe_allow_html=True)
                        
                        col_pkg1, col_pkg2, col_pkg3 = st.columns(3)
                        
                        with col_pkg1:
                            # Combined ZIP download would be ideal, but for now, just highlight both are available
                            try:
                                with open("tailored_resume.md", "r", encoding="utf-8") as f:
                                    resume_content_pkg = f.read()
                                with open("interview_materials.md", "r", encoding="utf-8") as f:
                                    interview_content_pkg = f.read()
                                
                                # Create a combined markdown file
                                combined_content = f"""# Complete Job Application Package

## 📄 Tailored Resume

{resume_content_pkg}

---

## 🎤 Interview Preparation Materials

{interview_content_pkg}

---

*Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
                                
                                st.download_button(
                                    label="📦 Download Complete Package",
                                    data=combined_content,
                                    file_name=f"job_application_package_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.md",
                                    mime="text/markdown",
                                    use_container_width=True,
                                    help="Downloads both resume and interview materials in one file",
                                    key="package_download_complete"
                                )
                            except FileNotFoundError:
                                st.button("📦 Package (Not Ready)", disabled=True, use_container_width=True)
                        
                        with col_pkg2:
                            # Individual resume download
                            try:
                                with open("tailored_resume.md", "r", encoding="utf-8") as f:
                                    resume_content_individual = f.read()
                                st.download_button(
                                    label="📄 Resume Only",
                                    data=resume_content_individual,
                                    file_name="tailored_resume.md",
                                    mime="text/markdown",
                                    use_container_width=True,
                                    key="package_resume_only"
                                )
                            except FileNotFoundError:
                                st.button("📄 Resume (Not Ready)", disabled=True, use_container_width=True)
                        
                        with col_pkg3:
                            # Individual interview materials download
                            try:
                                with open("interview_materials.md", "r", encoding="utf-8") as f:
                                    interview_content_individual = f.read()
                                st.download_button(
                                    label="🎤 Interview Q&A Only",
                                    data=interview_content_individual,
                                    file_name="interview_materials.md",
                                    mime="text/markdown",
                                    use_container_width=True,
                                    key="package_interview_only"
                                )
                            except FileNotFoundError:
                                st.button("🎤 Interview Q&A (Not Ready)", disabled=True, use_container_width=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)

                    except Exception as e:
                        st.markdown(f'<div class="alert alert-error">❌ An error occurred: {str(e)}</div>', unsafe_allow_html=True)
                        st.info("💡 Please check your API keys and try again.")

    with col2:
        # Quick Stats/Info Panel
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-header">📊 Process Status</div>', unsafe_allow_html=True)

        if st.session_state.resume_file:
            st.success(f"� Resume: {st.session_state.resume_file.name}")
        else:
            st.info("� Resume: Using default")

        if st.session_state.input_method == "Job Posting URL" and st.session_state.job_url:
            st.success("🌐 Job URL: Provided")
        elif st.session_state.input_method == "Upload Job Description" and st.session_state.job_description:
            st.success("📄 Job Description: Uploaded")
        else:
            st.warning("🔄 Job Details: Not provided")

        st.markdown("---")
        st.markdown("### 🎯 What Happens Next:")
        st.info("� **Research**: AI analyzes job requirements")
        st.info("👤 **Profile**: Extracts candidate information")
        st.info("📝 **Tailor**: Customizes resume to job")
        st.info("💬 **Prepare**: Generates interview questions")

        st.markdown('</div>', unsafe_allow_html=True)

def render_interview_practice_page():
    """Render the interview practice page"""
    if InterviewPracticeManager is None:
        st.error("Interview practice functionality is not available. Please check the installation.")
        return
    
    st.markdown('<h1 class="main-header">🎤 Interview Practice Platform</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Practice interviews with AI-powered feedback and analytics</p>', unsafe_allow_html=True)
    
    # Initialize interview manager
    if "interview_manager" not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = None
    
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""
    
    manager = st.session_state.interview_manager
    
    # User profile setup
    if not st.session_state.user_name:
        st.markdown('<div class="feature-card">', unsafe_allow_html=True)
        st.subheader("👤 User Profile Setup")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            user_name = st.text_input("Enter your name:", placeholder="Your Name")
        with col2:
            if st.button("Set Profile", type="primary") and user_name.strip():
                st.session_state.user_name = user_name.strip()
                st.success(f"Welcome, {user_name}!")
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Show welcome message
    st.success(f"👋 Welcome back, {st.session_state.user_name}!")
    
    # Check for active session
    current_session = None
    if st.session_state.current_session_id:
        current_session = manager.load_session(st.session_state.current_session_id)
    
    if not current_session:
        render_interview_setup(manager)
    else:
        render_active_interview_session(manager, current_session)

def render_interview_setup(manager):
    """Render interview session setup"""
    
    st.markdown('<div class="feature-card">', unsafe_allow_html=True)
    st.subheader("🎯 Start New Interview Practice Session")
    
    # Load categories
    categories = manager.get_categories()
    if not categories:
        st.error("No question categories available!")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Category selection
        category_options = {}
        for cat in categories:
            category_options[f"{cat['name']} - {cat['description']}"] = cat['name']
        
        selected_display = st.selectbox(
            "Select Interview Category:",
            list(category_options.keys())
        )
        selected_category = category_options[selected_display]
        
        # Show category details
        category_data = next(cat for cat in categories if cat['name'] == selected_category)
        
        st.info(f"""
        **📋 {category_data['name']} Questions**
        
        **Description:** {category_data['description']}
        
        **Difficulty:** {category_data['difficulty'].title()}
        
        **Available Questions:** {len(category_data['questions'])}
        """)
    
    with col2:
        # Session settings
        st.markdown("### ⚙️ Session Settings")
        
        num_questions = st.slider(
            "Number of Questions:",
            min_value=1,
            max_value=min(10, len(category_data['questions'])),
            value=5
        )
        
        show_timer = st.checkbox("Enable Question Timer", value=True)
        
        if show_timer:
            st.info("⏱️ Each question will have a recommended time limit")
        
        # Start session button
        st.markdown("---")
        if st.button("🚀 Start Interview Session", type="primary", use_container_width=True):
            # Create new session
            session_id = manager.create_session(
                st.session_state.user_name,
                selected_category,
                num_questions
            )
            st.session_state.current_session_id = session_id
            st.session_state.show_timer = show_timer
            st.success("Session created! Starting your interview practice...")
            time.sleep(1)
            st.rerun()
    
    # Show sample questions
    st.markdown("### 👀 Sample Questions")
    sample_questions = category_data['questions'][:3]
    for i, q in enumerate(sample_questions, 1):
        st.write(f"**{i}.** {q['question']}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_active_interview_session(manager, session_data):
    """Render active interview session"""
    
    current_question_index = session_data.get("current_question_index", 0)
    questions = session_data.get("questions", [])
    answers = session_data.get("answers", [])
    
    # Session progress
    progress = (current_question_index / len(questions)) if questions else 0
    st.progress(progress, text=f"Question {current_question_index + 1} of {len(questions)}")
    
    if current_question_index >= len(questions):
        # Session completed
        render_session_completed(manager, session_data)
        return
    
    # Current question
    current_question = questions[current_question_index]
    
    st.markdown('<div class="feature-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
        ### Question {current_question_index + 1}
        
        **{current_question['question']}**
        
        **Focus Areas:** {', '.join(current_question.get('focus_areas', []))}
        
        **Recommended Structure:** {current_question.get('ideal_structure', 'Clear and structured response')}
        """)
    
    with col2:
        # Timer display (simplified for now)
        time_limit = current_question.get("time_limit", 120)
        st.info(f"⏱️ Recommended Time: {time_limit // 60}:{time_limit % 60:02d}")
    
    # Answer input
    st.markdown("### 🎤 Your Answer")
    
    # Check if already answered
    existing_answer = ""
    if current_question_index < len(answers) and answers[current_question_index]:
        existing_answer = answers[current_question_index].get("text", "")
    
    answer_text = st.text_area(
        "Type your answer here:",
        value=existing_answer,
        height=200,
        placeholder="Share your experience using the STAR method (Situation, Task, Action, Result)..."
    )
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("💾 Save Answer"):
            if answer_text.strip():
                manager.save_answer(
                    st.session_state.current_session_id,
                    current_question_index,
                    answer_text
                )
                st.success("Answer saved!")
                time.sleep(1)
                st.rerun()
            else:
                st.warning("Please provide an answer before saving.")
    
    with col2:
        if st.button("⏭️ Next Question"):
            # Save current answer if provided
            if answer_text.strip():
                manager.save_answer(
                    st.session_state.current_session_id,
                    current_question_index,
                    answer_text
                )
            
            # Move to next question
            session_data["current_question_index"] = current_question_index + 1
            manager.save_session(session_data)
            st.rerun()
    
    with col3:
        if current_question_index > 0:
            if st.button("⏮️ Previous"):
                session_data["current_question_index"] = current_question_index - 1
                manager.save_session(session_data)
                st.rerun()
    
    with col4:
        if st.button("🏁 Finish"):
            # Save current answer if provided
            if answer_text.strip():
                manager.save_answer(
                    st.session_state.current_session_id,
                    current_question_index,
                    answer_text
                )
            
            # Mark session as completed
            session_data["completed"] = True
            manager.save_session(session_data)
            st.success("Session completed!")
            time.sleep(1)
            st.rerun()
    
    # Show feedback if answer exists
    if existing_answer:
        feedback = session_data.get("feedback", [])
        if (current_question_index < len(feedback) and 
            feedback[current_question_index] and 
            not feedback[current_question_index].get("error")):
            
            with st.expander("🎯 AI Feedback", expanded=True):
                feedback_data = feedback[current_question_index]
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(feedback_data.get("raw_feedback", "Feedback not available"))
                with col2:
                    score = feedback_data.get("score", 0)
                    score_color = "🟢" if score >= 4 else "🟡" if score >= 3 else "🔴"
                    st.metric("Score", f"{score}/5 {score_color}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_session_completed(manager, session_data):
    """Render completed session summary"""
    
    st.success("🎉 Interview Session Completed!")
    
    # Calculate stats
    stats = manager.calculate_session_stats(session_data)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Questions Completed", f"{stats['answered_questions']}/{stats['total_questions']}")
    
    with col2:
        st.metric("Average Score", f"{stats['average_score']:.1f}/5" if stats['average_score'] > 0 else "N/A")
    
    with col3:
        st.metric("Completion Rate", f"{stats['completion_rate']:.1f}%")
    
    with col4:
        st.metric("Time Spent", stats['time_spent'])
    
    # Show detailed feedback
    if render_session_analytics and render_feedback_summary:
        render_session_analytics(session_data, stats)
        render_feedback_summary(session_data)
    else:
        st.info("Detailed analytics not available.")
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Start New Session"):
            st.session_state.current_session_id = None
            st.rerun()
    
    with col2:
        if st.button("📊 View Analytics"):
            # Switch to analytics page
            pass
    
    with col3:
        # Export session data
        if st.button("📤 Export Results"):
            json_data = manager.export_session_data(session_data["session_id"], "json")
            if json_data:
                st.download_button(
                    label="Download Session Report",
                    data=json_data,
                    file_name=f"interview_session_{session_data['session_id'][:8]}.json",
                    mime="application/json",
                    key="session_report_download"
                )

def render_analytics_page():
    """Render analytics and progress tracking page"""
    if InterviewPracticeManager is None:
        st.error("Interview practice functionality is not available. Please check the installation.")
        return
    
    st.markdown('<h1 class="main-header">📊 Progress Analytics</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Track your interview practice progress and performance</p>', unsafe_allow_html=True)
    
    # Initialize manager if not exists
    if "interview_manager" not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    if not st.session_state.get("user_name"):
        st.warning("Please set your user profile in the Interview Practice section first!")
        return
    
    manager = st.session_state.interview_manager
    user_sessions = manager.get_user_sessions(st.session_state.user_name)
    
    if not user_sessions:
        st.info("No interview sessions found. Complete some interviews to see analytics!")
        return
    
    # Overall stats
    st.markdown('<div class="feature-card">', unsafe_allow_html=True)
    st.subheader("📈 Overall Performance")
    
    total_sessions = len(user_sessions)
    total_questions = sum(len(s.get("questions", [])) for s in user_sessions)
    total_answers = sum(len([a for a in s.get("answers", []) if a]) for s in user_sessions)
    
    # Calculate average score across all sessions
    all_scores = []
    for session in user_sessions:
        for feedback in session.get("feedback", []):
            if feedback and isinstance(feedback, dict) and "score" in feedback:
                all_scores.append(feedback["score"])
    
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Sessions", total_sessions)
    
    with col2:
        st.metric("Questions Practiced", total_questions)
    
    with col3:
        st.metric("Average Score", f"{avg_score:.1f}/5" if avg_score > 0 else "N/A")
    
    with col4:
        completion_rate = (total_answers / total_questions * 100) if total_questions > 0 else 0
        st.metric("Overall Completion", f"{completion_rate:.1f}%")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detailed analytics
    if render_progress_tracking and render_comparison_analytics:
        render_progress_tracking(manager, st.session_state.user_name)
        render_comparison_analytics(manager, user_sessions)
    else:
        st.info("Detailed analytics not available.")
    
    # Recent sessions
    st.markdown('<div class="feature-card">', unsafe_allow_html=True)
    st.subheader("📚 Recent Sessions")
    
    for i, session in enumerate(user_sessions[:5]):  # Show last 5 sessions
        stats = manager.calculate_session_stats(session)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.write(f"**{session.get('category', 'Unknown')} Interview**")
            try:
                start_time = datetime.datetime.fromisoformat(session["start_time"])
                st.write(f"📅 {start_time.strftime('%Y-%m-%d %H:%M')}")
            except:
                st.write("📅 Unknown date")
        
        with col2:
            st.write(f"📊 {stats['answered_questions']}/{stats['total_questions']} questions")
            if stats['average_score'] > 0:
                st.write(f"⭐ {stats['average_score']:.1f}/5 avg score")
        
        with col3:
            status = "✅ Completed" if session.get('completed') else "🔄 In Progress"
            st.write(status)
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()