import streamlit as st
import os
from crewai import Crew, Agent, Task, Process
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import WebsiteSearchTool, SerperDevTool, FileReadTool
from langchain_openai import ChatOpenAI
import json
from interview_manager import InterviewPracticeManager
import interview_analytics

# Set page configuration
st.set_page_config(
    page_title="Job Application Tailor & Interview Prep",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with improved UX features
st.markdown("""
    <style>
    /* Main theme colors and typography */
    .main {
        padding: 1rem 2rem;
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        min-height: 100vh;
    }
    
    /* Step indicator */
    .step-indicator {
        display: flex;
        justify-content: space-between;
        margin-bottom: 2rem;
        padding: 1rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .step {
        flex: 1;
        text-align: center;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0 0.5rem;
        transition: all 0.3s ease;
    }
    
    .step.active {
        background: #667eea;
        color: white;
        transform: translateY(-2px);
    }
    
    .step.completed {
        background: #4CAF50;
        color: white;
    }
    
    /* Enhanced form sections */
    .form-section {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        border-left: 4px solid #667eea;
    }
    
    /* Results sections */
    .result-section {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        border: 2px solid #e8f4f8;
    }
    
    /* Enhanced buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.4);
    }
    
    /* Tooltips */
    .tooltip {
        position: relative;
        display: inline-block;
        cursor: help;
    }
    
    .tooltip .tooltiptext {
        visibility: hidden;
        width: 200px;
        background-color: #333;
        color: #fff;
        text-align: center;
        border-radius: 6px;
        padding: 5px;
        position: absolute;
        z-index: 1;
        bottom: 125%;
        left: 50%;
        margin-left: -100px;
        opacity: 0;
        transition: opacity 0.3s;
    }
    
    .tooltip:hover .tooltiptext {
        visibility: visible;
        opacity: 1;
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0.25rem;
    }
    
    .status-success {
        background: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    
    .status-warning {
        background: #fff3cd;
        color: #856404;
        border: 1px solid #ffeaa7;
    }
    
    .status-error {
        background: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    
    /* Upload zone enhancement */
    .upload-zone {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9ff;
        transition: all 0.3s ease;
    }
    
    .upload-zone:hover {
        border-color: #764ba2;
        background: #f0f2ff;
    }
    
    /* Loading animations */
    .skeleton {
        animation: skeleton-loading 1s linear infinite alternate;
    }
    
    @keyframes skeleton-loading {
        0% { opacity: 1; }
        100% { opacity: 0.4; }
    }
    
    /* Toast notifications */
    .toast {
        position: fixed;
        top: 20px;
        right: 20px;
        background: #4CAF50;
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 5px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    }
    
    @keyframes slideIn {
        from { transform: translateX(100%); }
        to { transform: translateX(0); }
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .main { padding: 0.5rem 1rem; }
        .form-section { padding: 1rem; }
        .result-section { padding: 1rem; }
        .step-indicator { flex-direction: column; }
        .step { margin: 0.25rem 0; }
    }
    
    /* Accessibility improvements */
    .stButton > button:focus {
        outline: 3px solid #667eea;
        outline-offset: 2px;
    }
    
    /* High contrast mode support */
    @media (prefers-contrast: high) {
        .form-section { border-width: 3px; }
        .result-section { border-width: 3px; }
    }
    
    /* Reduced motion for accessibility */
    @media (prefers-reduced-motion: reduce) {
        * {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

# Helper functions for UX enhancements
def show_step_indicator(current_step, steps):
    """Display step indicator showing current progress"""
    step_html = '<div class="step-indicator">'
    for i, step in enumerate(steps):
        if i < current_step:
            step_html += f'<div class="step completed">✓ {step}</div>'
        elif i == current_step:
            step_html += f'<div class="step active">{step}</div>'
        else:
            step_html += f'<div class="step">{step}</div>'
    step_html += '</div>'
    st.markdown(step_html, unsafe_allow_html=True)

def show_tooltip(text, tooltip_text):
    """Display text with tooltip on hover"""
    return f'''
    <div class="tooltip">{text}
        <span class="tooltiptext">{tooltip_text}</span>
    </div>
    '''

def show_status_badge(text, status_type="success"):
    """Display a status badge with appropriate styling"""
    return f'<span class="status-badge status-{status_type}">{text}</span>'

def validate_file_upload(uploaded_file, allowed_types, max_size_mb=5):
    """Validate uploaded file type and size"""
    if uploaded_file is None:
        return False, "Please upload a file"
    
    if uploaded_file.type not in allowed_types:
        return False, f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
    
    if uploaded_file.size > max_size_mb * 1024 * 1024:
        return False, f"File too large. Maximum size: {max_size_mb}MB"
    
    return True, "File is valid"

def validate_job_url(url):
    """Validate job posting URL"""
    if not url:
        return False, "Please enter a job posting URL"
    
    if not url.startswith(('http://', 'https://')):
        return False, "URL must start with http:// or https://"
    
    # Basic URL pattern validation
    import re
    pattern = r'^https?://(?:[-\w.])+(?:\:[0-9]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:\#(?:[\w.])*)?)?$'
    if not re.match(pattern, url):
        return False, "Please enter a valid URL"
    
    return True, "URL is valid"

def show_onboarding_help():
    """Display onboarding help for new users"""
    if 'show_help' not in st.session_state:
        st.session_state.show_help = True
    
    if st.session_state.show_help:
        with st.expander("🆘 Need Help Getting Started?", expanded=True):
            st.markdown("""
            **Welcome to the Job Application Tailor & Interview Prep Tool!** 
            
            Here's how to use this app:
            
            1. **📄 Upload Your Resume**: Upload your current resume in PDF, DOCX, or TXT format
            2. **🔗 Enter Job URL**: Paste the URL of the job posting you're applying for
            3. **🚀 Generate Application**: Click to create tailored resume and interview materials
            4. **🎤 Practice Interview**: Use our interactive interview practice tool
            5. **📊 Track Progress**: Monitor your preparation with analytics
            
            **Tips for best results:**
            - Use a well-formatted resume with clear sections
            - Ensure the job posting URL contains detailed job requirements
            - Practice interview questions multiple times for better performance
            """)
            
            if st.button("Got it! Hide this help"):
                st.session_state.show_help = False
                st.rerun()

def render_job_tailor_page():
    """Render the job application tailoring page"""
    st.header("💼 Job Application Tailor")
    st.markdown("Upload your resume and provide a job posting URL to generate tailored application materials.")
    
    # Show onboarding help for new users
    show_onboarding_help()
    
    # Step indicator
    steps = ["Upload Resume", "Enter Job Details", "Generate Application", "Review Results"]
    current_step = 0
    
    if 'uploaded_resume' in st.session_state and st.session_state.uploaded_resume is not None:
        current_step = 1
    if 'job_url' in st.session_state and st.session_state.job_url:
        current_step = 2
    if st.session_state.get('application_generated', False):
        current_step = 3
    
    show_step_indicator(current_step, steps)
    
    st.title("🚀 Job Application Tailor")
    
    # Form section with enhanced styling
    st.markdown('<div class="form-section">', unsafe_allow_html=True)
    
    # File upload section with validation
    st.markdown("### 📄 Upload Your Resume")
    uploaded_file = st.file_uploader(
        "Choose your resume file", 
        type=['pdf', 'docx', 'txt'],
        help="Upload your current resume. Supported formats: PDF, DOCX, TXT (Max 5MB)"
    )
    
    if uploaded_file:
        is_valid, message = validate_file_upload(
            uploaded_file, 
            ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
        )
        if is_valid:
            st.success(f"✅ {message}")
            st.session_state.uploaded_resume = uploaded_file
            
            # Save uploaded file
            with open(f"uploaded_resume_{uploaded_file.name}", "wb") as f:
                f.write(uploaded_file.getbuffer())
        else:
            st.error(f"❌ {message}")
    
    # Job URL section with validation
    st.markdown("### 🔗 Job Posting URL")
    job_url = st.text_input(
        "Enter the job posting URL",
        placeholder="https://company.com/jobs/position",
        help="Paste the complete URL of the job posting you're applying for"
    )
    
    if job_url:
        is_valid, message = validate_job_url(job_url)
        if is_valid:
            st.success(f"✅ {message}")
            st.session_state.job_url = job_url
        else:
            st.error(f"❌ {message}")
    
    # Generate button with enhanced validation
    if st.button("🚀 Generate Tailored Application", use_container_width=True):
        if not uploaded_file:
            st.error("❌ Please upload your resume first")
        elif not job_url:
            st.error("❌ Please enter a job posting URL")
        else:
            is_url_valid, url_message = validate_job_url(job_url)
            is_file_valid, file_message = validate_file_upload(
                uploaded_file,
                ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
            )
            
            if not is_url_valid:
                st.error(f"❌ URL Error: {url_message}")
            elif not is_file_valid:
                st.error(f"❌ File Error: {file_message}")
            else:
                # Enhanced progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    status_text.text("🔄 Initializing AI crew...")
                    progress_bar.progress(10)
                    
                    # CrewAI setup and execution (same as before)
                    @CrewBase
                    class JobApplicationCrew():
                        agents_config = 'config/agents.yaml'
                        tasks_config = 'config/tasks.yaml'

                        @agent
                        def researcher(self) -> Agent:
                            return Agent(
                                config=self.agents_config['researcher'],
                                tools=[SerperDevTool(), WebsiteSearchTool()],
                                verbose=True,
                                llm=ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
                            )

                        @agent
                        def profiler(self) -> Agent:
                            return Agent(
                                config=self.agents_config['profiler'],
                                tools=[SerperDevTool(), WebsiteSearchTool()],
                                verbose=True,
                                llm=ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
                            )

                        @agent 
                        def resume_strategist(self) -> Agent:
                            return Agent(
                                config=self.agents_config['resume_strategist'],
                                tools=[SerperDevTool(), FileReadTool()],
                                verbose=True,
                                llm=ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
                            )

                        @agent
                        def interview_preparer(self) -> Agent:
                            return Agent(
                                config=self.agents_config['interview_preparer'],
                                tools=[SerperDevTool(), FileReadTool()],
                                verbose=True,
                                llm=ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
                            )

                        @task
                        def research_task(self) -> Task:
                            return Task(
                                config=self.tasks_config['research_task'],
                                agent=self.researcher()
                            )

                        @task
                        def profile_task(self) -> Task:
                            return Task(
                                config=self.tasks_config['profile_task'],
                                agent=self.profiler()
                            )

                        @task  
                        def resume_strategy_task(self) -> Task:
                            return Task(
                                config=self.tasks_config['resume_strategy_task'],
                                agent=self.resume_strategist(),
                                output_file='tailored_resume.md'
                            )

                        @task
                        def interview_preparation_task(self) -> Task:
                            return Task(
                                config=self.tasks_config['interview_preparation_task'],
                                agent=self.interview_preparer(),
                                output_file='interview_materials.md'
                            )

                        @crew
                        def crew(self) -> Crew:
                            return Crew(
                                agents=self.agents,
                                tasks=self.tasks,
                                process=Process.sequential,
                                verbose=True
                            )

                    progress_bar.progress(20)
                    status_text.text("🔍 Analyzing job requirements...")
                    
                    crew = JobApplicationCrew().crew()
                    
                    progress_bar.progress(40)
                    status_text.text("📝 Creating tailored resume...")
                    
                    inputs = {
                        'job_posting_url': job_url,
                        'github_url': '',  # Will be extracted from resume if present
                        'personal_writeup': f"Resume file: uploaded_resume_{uploaded_file.name}. Please analyze the uploaded resume content and extract relevant information for job application tailoring."
                    }
                    
                    progress_bar.progress(60)
                    status_text.text("🎤 Preparing interview materials...")
                    
                    result = crew.kickoff(inputs=inputs)
                    
                    progress_bar.progress(80)
                    status_text.text("✅ Finalizing application...")
                    
                    st.session_state.application_generated = True
                    
                    progress_bar.progress(100)
                    status_text.text("🎉 Application generated successfully!")
                    
                    # Clear progress indicators after short delay
                    import time
                    time.sleep(1)
                    progress_bar.empty()
                    status_text.empty()
                    
                    st.success("🎉 Your tailored application has been generated successfully!")
                    st.rerun()
                    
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
        st.header("📄 Tailored Resume")
        
        try:
            with open("tailored_resume.md", "r", encoding="utf-8") as f:
                resume_content = f.read()
            st.markdown(resume_content)
            
            # Download buttons
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    label="📄 Download Resume",
                    data=resume_content,
                    file_name="tailored_resume.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key="resume_download_1"
                )
            
            with col2:
                # Try to provide interview materials download too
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
        st.header("🎤 Interview Preparation")
        
        try:
            with open("interview_materials.md", "r", encoding="utf-8") as f:
                interview_content = f.read()
            st.markdown(interview_content)
            
            # Download buttons
            col3, col4 = st.columns(2)
            with col3:
                st.download_button(
                    label="🎤 Download Interview Q&A",
                    data=interview_content,
                    file_name="interview_materials.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key="interview_download_2"
                )
            
            with col4:
                # Try to provide resume download too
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

def render_interview_practice_page():
    """Render the interview practice page"""
    st.title("🎤 Interview Practice")
    
    # Initialize interview manager
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    manager = st.session_state.interview_manager
    
    # Initialize session state variables
    if 'interview_user_name' not in st.session_state:
        st.session_state.interview_user_name = "User"
    if 'current_interview_session' not in st.session_state:
        st.session_state.current_interview_session = None
    if 'show_create_form' not in st.session_state:
        st.session_state.show_create_form = False
    
    # User name input
    user_name = st.text_input("Enter your name:", value=st.session_state.interview_user_name)
    if user_name != st.session_state.interview_user_name:
        st.session_state.interview_user_name = user_name
        st.session_state.current_interview_session = None  # Reset session when user changes
    
    # Get user sessions
    user_sessions = manager.get_user_sessions(user_name)
    
    # Session management section
    st.markdown("### 📋 Session Management")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if user_sessions:
            # Show existing sessions
            session_options = {}
            session_display = ["Select a session..."]
            
            for session in user_sessions:
                display_name = f"Session {session['session_id'][:8]} - {session.get('category', 'Unknown')} ({session.get('start_time', 'N/A')[:10]})"
                session_display.append(display_name)
                session_options[display_name] = session['session_id']
            
            selected_display = st.selectbox(
                "Choose an existing session:",
                session_display,
                key="session_selector_new"
            )
            
            if selected_display != "Select a session..." and selected_display in session_options:
                selected_session_id = session_options[selected_display]
                if st.session_state.current_interview_session != selected_session_id:
                    # Clear any old session-specific state to prevent mixing
                    old_session = st.session_state.get('current_interview_session')
                    if old_session:
                        keys_to_clear = [k for k in st.session_state.keys() 
                                       if old_session in str(k)]
                        for key in keys_to_clear:
                            try:
                                del st.session_state[key]
                            except KeyError:
                                pass
                    
                    st.session_state.current_interview_session = selected_session_id
                    st.session_state.show_create_form = False
                    st.success(f"✅ Switched to session: {selected_session_id[:8]}")
                    st.rerun()
        else:
            st.info("No existing sessions found.")
    
    with col2:
        if st.button("🆕 Create New Session", use_container_width=True):
            st.session_state.show_create_form = True
            st.session_state.current_interview_session = None
            st.rerun()
    
    # Show create session form if requested
    if st.session_state.show_create_form:
        st.markdown("### 🎯 Create New Session")
        categories = manager.get_categories()
        
        if categories:
            col1, col2 = st.columns(2)
            with col1:
                selected_cat = st.selectbox("Choose practice category:", [cat['name'] for cat in categories])
            with col2:
                num_questions = st.slider("Number of questions:", 1, 10, 5)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Create Session", use_container_width=True):
                    session_id = manager.create_session(user_name, selected_cat, num_questions)
                    st.session_state.current_interview_session = session_id
                    st.session_state.show_create_form = False
                    st.success(f"✅ Created session: {session_id[:8]}")
                    st.rerun()
            
            with col2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state.show_create_form = False
                    st.rerun()
        else:
            st.error("No question categories available")
    
    # Display current session if selected
    current_session_id = st.session_state.current_interview_session
    if current_session_id:
        session_data = manager.load_session(current_session_id)
        if session_data and session_data.get('session_id') == current_session_id:  # Verify session ID matches
            # Session info
            st.markdown("### 📊 Current Session Info")
            stats = manager.calculate_session_stats(session_data)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Session ID", current_session_id[:8])
            with col2:
                st.metric("Category", session_data.get('category', 'Unknown'))
            with col3:
                st.metric("Questions Answered", stats.get('answered_questions', 0))
            with col4:
                st.metric("Completion", f"{stats.get('completion_rate', 0):.1f}%")
            
            # Question practice interface
            if session_data.get('questions'):
                st.markdown("### 📝 Practice Questions")
                questions = session_data['questions']
                
                # Question selector with better key management
                question_options = [f"Q{i+1}: {q['question'][:50]}..." for i, q in enumerate(questions)]
                
                # Use session state for question index
                question_key = f"question_idx_{current_session_id}"
                if question_key not in st.session_state:
                    st.session_state[question_key] = 0
                
                selected_idx = st.selectbox(
                    "Select a question:", 
                    range(len(question_options)), 
                    format_func=lambda x: question_options[x],
                    index=st.session_state[question_key],
                    key=f"question_selector_{current_session_id}"
                )
                
                # Update session state when selection changes
                if selected_idx != st.session_state[question_key]:
                    st.session_state[question_key] = selected_idx
                
                current_question = questions[selected_idx]
                
                # Display question details
                st.markdown("#### 🎯 Question")
                st.info(current_question['question'])
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Focus Areas:** " + ", ".join(current_question.get('focus_areas', [])))
                with col2:
                    st.markdown("**Expected Structure:** " + current_question.get('ideal_structure', 'Clear response'))
                
                # Answer input with unique key
                answer_key = f"answer_{current_session_id}_{selected_idx}"
                user_answer = st.text_area(
                    "Type your answer here:",
                    height=200,
                    help="Practice answering as if you're in a real interview. Use the STAR method (Situation, Task, Action, Result) for behavioral questions.",
                    key=answer_key
                )
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("💾 Save Answer", use_container_width=True, key=f"save_{current_session_id}_{selected_idx}"):
                        if user_answer.strip():
                            success = manager.save_answer(current_session_id, selected_idx, user_answer.strip())
                            if success:
                                st.success(f"✅ Answer saved for Q{selected_idx + 1} in session {current_session_id[:8]}!")
                                # Clear the answer input after saving
                                st.session_state[answer_key] = ""
                                st.rerun()
                            else:
                                st.error("Failed to save answer")
                        else:
                            st.warning("⚠️ Please enter an answer first")
                
                with col2:
                    if st.button("🤖 Get AI Feedback", use_container_width=True, key=f"feedback_{current_session_id}_{selected_idx}"):
                        if user_answer.strip():
                            with st.spinner(f"Generating AI feedback for Q{selected_idx + 1}..."):
                                try:
                                    # First save the answer if not already saved
                                    manager.save_answer(current_session_id, selected_idx, user_answer.strip())
                                    
                                    # Generate feedback
                                    feedback = manager.generate_ai_feedback(current_question, user_answer.strip())
                                    if feedback and 'error' not in feedback:
                                        # Save feedback separately to prevent mixing
                                        save_success = manager.save_feedback(current_session_id, selected_idx, feedback)
                                        
                                        if save_success:
                                            st.markdown(f"#### 🎯 AI Feedback (Q{selected_idx + 1}, Session: {current_session_id[:8]})")
                                            if 'raw_feedback' in feedback:
                                                st.markdown(feedback['raw_feedback'])
                                                if 'score' in feedback:
                                                    st.metric("Score", f"{feedback['score']}/5")
                                            else:
                                                st.info("Feedback generated but format issue detected")
                                            
                                            st.success(f"✅ Feedback saved for Q{selected_idx + 1}!")
                                            st.rerun()
                                        else:
                                            st.error("Failed to save feedback")
                                    else:
                                        st.error(f"Error generating feedback: {feedback.get('error', 'Unknown error')}")
                                except Exception as e:
                                    st.error(f"Error generating feedback: {str(e)}")
                        else:
                            st.warning("⚠️ Please enter an answer first")
                
                with col3:
                    if st.button("⏭️ Next Question", use_container_width=True, key=f"next_{current_session_id}_{selected_idx}"):
                        next_idx = (selected_idx + 1) % len(questions)
                        st.session_state[question_key] = next_idx
                        st.rerun()
                
                # Show previous answers for this question
                answers = session_data.get('answers', [])
                feedbacks = session_data.get('feedback', [])
                
                if len(answers) > selected_idx and answers[selected_idx] is not None:
                    answer_data = answers[selected_idx]
                    st.markdown(f"#### 📋 Saved Answer (Q{selected_idx + 1})")
                    with st.expander(f"View saved answer for Question {selected_idx + 1}", expanded=True):
                        # Verify this is the right session data
                        st.caption(f"Session: {current_session_id[:8]} | Question {selected_idx + 1}")
                        
                        st.markdown("**Your Answer:**")
                        st.write(answer_data.get('text', 'No answer'))
                        
                        # Show feedback if available
                        if len(feedbacks) > selected_idx and feedbacks[selected_idx] is not None:
                            feedback_data = feedbacks[selected_idx]
                            
                            # Verify feedback matches this session and question
                            if (feedback_data.get('session_id') == current_session_id and 
                                feedback_data.get('question_index') == selected_idx):
                                
                                if 'raw_feedback' in feedback_data:
                                    st.markdown("**AI Feedback:**")
                                    st.markdown(feedback_data['raw_feedback'])
                                
                                if 'score' in feedback_data:
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.metric("Score", f"{feedback_data['score']}/5")
                                    with col2:
                                        st.caption(f"Generated: {feedback_data.get('timestamp', 'Unknown')}")
                            else:
                                st.warning("⚠️ Feedback data mismatch detected - not showing potentially incorrect feedback")
                        else:
                            st.info("💡 No AI feedback yet - click 'Get AI Feedback' to generate")
                        
                        st.caption(f"Answered on: {answer_data.get('timestamp', 'Unknown')}")
            else:
                st.warning("No questions found in this session")
        else:
            st.error(f"Session {current_session_id} not found")
    else:
        st.info("👆 Please select an existing session or create a new one to start practicing")

def render_analytics_page():
    """Render the progress analytics page"""
    st.title("📊 Progress Analytics")
    
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    manager = st.session_state.interview_manager
    
    sessions = manager.get_all_sessions()
    
    if not sessions:
        st.info("📈 No interview sessions found. Start practicing to see your analytics!")
        return
    
    # Overview metrics
    st.markdown("### 📈 Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_sessions = len(sessions)
    total_questions = sum(len(session.get('answers', [])) for session in sessions)
    completed_sessions = sum(1 for session in sessions if session.get('completed', False))
    
    with col1:
        st.metric("Total Sessions", total_sessions)
    with col2:
        st.metric("Questions Answered", total_questions)
    with col3:
        st.metric("Completed Sessions", completed_sessions)
    with col4:
        completion_rate = (completed_sessions / total_sessions * 100) if total_sessions > 0 else 0
        st.metric("Completion Rate", f"{completion_rate:.1f}%")
    
    # Charts
    st.markdown("### 📊 Performance Analytics")
    
    # Use analytics functions to render charts
    all_sessions = manager.get_user_sessions()
    if all_sessions:
        # Render progress tracking
        interview_analytics.render_progress_tracking(manager, None)
        
        # Render comparison analytics if multiple sessions
        if len(all_sessions) > 1:
            interview_analytics.render_comparison_analytics(manager, all_sessions)
    
    # Session details
    st.markdown("### 📋 Session History")
    
    # Export functionality
    col1, col2 = st.columns([3, 1])
    with col2:
        if sessions:
            export_format = st.selectbox("Choose format:", ["JSON", "CSV", "TXT"])
            
            if st.button("📥 Export Data", use_container_width=True):
                # Get first session ID for export (or implement batch export)
                if sessions:
                    session_id = sessions[0].get('session_id')
                    if session_id:
                        try:
                            data = manager.export_session_data(session_id, export_format.lower())
                            
                            if export_format == "JSON":
                                st.download_button(
                                    "Download JSON",
                                    data,
                                    "interview_session.json",
                                    "application/json",
                                    key="session_report_download"
                                )
                            elif export_format == "CSV":
                                st.download_button(
                                    "Download CSV", 
                                    data,
                                    "interview_session.csv",
                                    "text/csv"
                                )
                            else:  # TXT
                                st.download_button(
                                    "Download TXT",
                                    data,
                                    "interview_session.txt",
                                    "text/plain"
                                )
                        except Exception as e:
                            st.error(f"Export failed: {e}")
        else:
            st.info("No sessions available to export")
    
    # Session list
    if sessions:
        st.markdown('<div class="result-section">', unsafe_allow_html=True)
        for session in sessions:
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**Session {session.get('session_id', 'Unknown')}**")
                st.caption(f"Date: {session.get('start_time', 'Unknown')}")
            
            with col2:
                questions_count = len(session.get('answers', []))
                st.write(f"Questions: {questions_count}")
            
            with col3:
                status = "✅ Completed" if session.get('completed') else "🔄 In Progress"
                st.write(status)
        
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("No sessions found. Create a session in the Interview Practice tab to get started.")

def main():
    """Main application function"""
    
    # Sidebar navigation
    st.sidebar.title("🚀 Job Application Suite")
    
    # Add some styling to sidebar
    st.sidebar.markdown("""
        <style>
        .sidebar .sidebar-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        </style>
    """, unsafe_allow_html=True)
    
    page = st.sidebar.selectbox(
        "Choose a tool:",
        ["🚀 Job Application Tailor", "🎤 Interview Practice", "📊 Progress Analytics"]
    )
    
    # Navigation
    if page == "� User Profile":
        render_user_profile_page()
    elif page == "�🚀 Job Application Tailor":
        render_job_tailor_page()
    elif page == "🎤 Interview Practice":
        render_interview_practice_page()
    elif page == "📊 Progress Analytics":
        render_analytics_page()

if __name__ == "__main__":
    main()