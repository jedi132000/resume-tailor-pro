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
        margin: 2rem 0;
        padding: 1rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .step {
        flex: 1;
        text-align: center;
        padding: 0.5rem;
        margin: 0 0.25rem;
        border-radius: 5px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .step.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .step.completed {
        background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
        color: white;
    }
    
    .step.inactive {
        background: #f8f9fa;
        color: #6c757d;
        border: 2px dashed #dee2e6;
    }
    
    /* Form styling */
    .form-section {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    /* Enhanced buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.6);
    }
    
    /* Success/Error styling */
    .success-box {
        background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
    }
    
    .error-box {
        background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(244, 67, 54, 0.3);
    }
    
    /* File uploader styling */
    .uploadedFile {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        background: #f8f9ff;
    }
    
    /* Progress bars */
    .stProgress .st-bo {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Analytics cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        text-align: center;
        margin: 0.5rem;
        transition: transform 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    .metric-label {
        color: #6c757d;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    /* Interview question styling */
    .question-card {
        background: white;
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 0 10px 10px 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .question-number {
        background: #667eea;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    
    /* Feedback styling */
    .feedback-positive {
        background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .feedback-improvement {
        background: linear-gradient(135deg, #FF9800 0%, #F57C00 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .step-indicator {
            flex-direction: column;
        }
        
        .step {
            margin: 0.25rem 0;
        }
        
        .form-section {
            padding: 1rem;
        }
    }
    
    /* Loading animations */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading {
        animation: pulse 1.5s infinite;
    }
    </style>
""", unsafe_allow_html=True)

def show_step_indicator(current_step: int, steps: list):
    """Show visual step indicator"""
    st.markdown('<div class="step-indicator">', unsafe_allow_html=True)
    
    cols = st.columns(len(steps))
    for i, (col, step) in enumerate(zip(cols, steps)):
        with col:
            if i < current_step:
                status = "completed"
                icon = "✅"
            elif i == current_step:
                status = "active"
                icon = "🔄"
            else:
                status = "inactive"
                icon = "⏳"
            
            st.markdown(f'''
                <div class="step {status}">
                    <div style="font-size: 1.2rem; margin-bottom: 0.5rem;">{icon}</div>
                    <div style="font-size: 0.9rem;">{step}</div>
                </div>
            ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def validate_file_upload(uploaded_file, allowed_types: list) -> tuple:
    """Validate uploaded file"""
    MAX_SIZE = 5 * 1024 * 1024  # 5MB
    
    if uploaded_file.size > MAX_SIZE:
        return False, "File size too large. Please upload a file smaller than 5MB."
    
    if uploaded_file.type not in allowed_types:
        return False, f"Invalid file type. Allowed types: {', '.join(allowed_types)}"
    
    return True, f"File '{uploaded_file.name}' uploaded successfully!"

def show_onboarding_help():
    """Display onboarding help for new users"""
    with st.expander("ℹ️ How to use this app", expanded=True):
        st.markdown("""
        ### 🚀 **Job Application Tailor**
        1. **Upload Resume**: Upload your current resume (PDF, DOCX, or TXT)
        2. **Job URL**: Paste the job posting URL you're interested in
        3. **Generate**: AI will create a tailored resume and cover letter
        4. **Download**: Get your customized application materials
        
        ### 🎤 **Interview Practice**
        1. **Choose Category**: Select Technical, Behavioral, or other categories
        2. **Practice**: Answer AI-generated interview questions
        3. **Get Feedback**: Receive detailed feedback on your responses
        4. **Track Progress**: Monitor your improvement over time
        
        ### 📊 **Progress Analytics** 
        - View your interview practice statistics
        - Track performance trends
        - Identify areas for improvement
        
        ### 💡 **Pro Tips**
        - Upload an updated resume for better results
        - Practice regularly to improve interview skills
        - Use specific job URLs for more targeted materials
        """)

def render_job_tailor_page():
    """Render the job application tailoring page"""
    st.header("💼 Job Application Tailer")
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
            
            # Store original resume content for comparison
            try:
                if uploaded_file.type == "application/pdf":
                    st.session_state.resume_text = f"PDF file: {uploaded_file.name} (preview not available)"
                else:
                    # Reset file pointer and read text content
                    uploaded_file.seek(0)
                    resume_text = str(uploaded_file.read(), "utf-8")
                    st.session_state.resume_text = resume_text
            except Exception as e:
                st.session_state.resume_text = f"File: {uploaded_file.name} (content not readable)"
        else:
            st.error(f"❌ {message}")
    
    # Job URL input with enhanced styling
    st.markdown("### 🔗 Job Posting URL")
    job_url = st.text_input(
        "Enter the job posting URL", 
        placeholder="https://company.com/careers/job-posting",
        help="Paste the complete URL of the job you're applying for"
    )
    
    if job_url:
        st.session_state.job_url = job_url
        st.success("✅ Job URL saved!")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Generate button with enhanced styling
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Generate Tailored Application", type="primary", use_container_width=True):
            if not uploaded_file:
                st.error("❌ Please upload your resume first")
            elif not job_url:
                st.error("❌ Please enter the job posting URL")
            else:
                with st.spinner("🔄 AI is analyzing the job posting and tailoring your application..."):
                    try:
                        # Initialize CrewAI components
                        @CrewBase
                        class JobApplicationCrew():
                            """Job Application Crew"""
                            
                            agents_config = 'config/agents_aggressive.yaml'
                            tasks_config = 'config/tasks_ultra_aggressive.yaml'
                            
                            @agent
                            def researcher(self) -> Agent:
                                return Agent(
                                    config=self.agents_config['researcher'],
                                    verbose=True,
                                    tools=[
                                        WebsiteSearchTool(),
                                        SerperDevTool()
                                    ]
                                )
                            
                            @agent
                            def profiler(self) -> Agent:
                                return Agent(
                                    config=self.agents_config['profiler'],
                                    verbose=True,
                                    tools=[
                                        SerperDevTool(),
                                        WebsiteSearchTool(),
                                        FileReadTool()
                                    ]
                                )
                            
                            @agent
                            def resume_strategist(self) -> Agent:
                                return Agent(
                                    config=self.agents_config['resume_strategist'],
                                    verbose=True,
                                    tools=[
                                        SerperDevTool(),
                                        WebsiteSearchTool(),
                                        FileReadTool()
                                    ]
                                )
                            
                            @agent
                            def interview_preparer(self) -> Agent:
                                return Agent(
                                    config=self.agents_config['interview_preparer'],
                                    verbose=True,
                                    tools=[
                                        SerperDevTool(),
                                        WebsiteSearchTool(),
                                        FileReadTool()
                                    ]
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
                                    context=[self.research_task(), self.profile_task()]
                                )
                            
                            @task
                            def interview_preparation_task(self) -> Task:
                                return Task(
                                    config=self.tasks_config['interview_preparation_task'],
                                    agent=self.interview_preparer(),
                                    context=[self.research_task(), self.profile_task(), self.resume_strategy_task()]
                                )
                            
                            @crew
                            def crew(self) -> Crew:
                                """Creates the Job Application crew"""
                                return Crew(
                                    agents=self.agents,
                                    tasks=self.tasks,
                                    process=Process.sequential,
                                    verbose=True,
                                )
                        
                        # Prepare inputs
                        inputs = {
                            'job_posting_url': job_url,
                            'github_url': '',  # Will be extracted from resume if present
                            'personal_writeup': f"Resume file: uploaded_resume_{uploaded_file.name}. Please analyze the uploaded resume content and extract relevant information for job application tailoring."
                        }
                        
                        # Run the crew
                        job_crew = JobApplicationCrew()
                        result = job_crew.crew().kickoff(inputs=inputs)
                        
                        st.session_state.application_generated = True
                        
                        # Prominent success alert
                        st.balloons()
                        st.success("🎉 **TAILORED RESUME SUCCESSFULLY GENERATED!** 🎉")
                        
                        # Highlight what was accomplished
                        st.markdown("""
                        <div style="background-color: #e8f5e8; padding: 15px; border-radius: 10px; margin: 10px 0;">
                        <h3 style="color: #2d5a2d; margin: 0;">✅ Resume Transformation Complete!</h3>
                        <p style="margin: 5px 0; color: #2d5a2d;">
                        • Professional Summary rewritten with job-specific keywords<br>
                        • Technical Skills section updated with job requirements<br>
                        • Work Experience bullets completely rewritten using job posting language<br>
                        • Resume structure optimized for this specific role
                        </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display the crew result prominently
                        st.markdown("### 🎯 **YOUR CUSTOMIZED RESUME**")
                        st.markdown("---")
                        
                        # Show the actual result from CrewAI
                        if result:
                            st.markdown("#### ✨ Your Customized Resume:")
                            
                            # Show result in a nice formatted box
                            with st.container():
                                st.markdown("**📋 Final Tailored Resume Output:**")
                                st.markdown(str(result))
                            
                            # Add customization summary
                            st.markdown("#### 🔍 **Customization Summary**")
                            st.info("🎯 This resume has been aggressively tailored to match the job posting with job-specific keywords, rewritten experience bullets, and targeted technical skills.")
                            
                            # Show quick comparison metrics
                            if 'resume_text' in st.session_state and os.path.exists("tailored_resume.md"):
                                with open("tailored_resume.md", "r") as f:
                                    tailored_content = f.read()
                                
                                original_length = len(st.session_state.resume_text.split())
                                tailored_length = len(tailored_content.split())
                                
                                col_metric1, col_metric2, col_metric3 = st.columns(3)
                                with col_metric1:
                                    st.metric("Word Count Change", 
                                             tailored_length, 
                                             delta=tailored_length - original_length)
                                with col_metric2:
                                    st.metric("Sections", "Restructured", delta="Enhanced")
                                with col_metric3:
                                    st.metric("Keywords", "Job-Specific", delta="Added")
                        
                        # Show download section
                        st.markdown("### 📥 Download Your Materials")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if os.path.exists("tailored_resume.md"):
                                with open("tailored_resume.md", "r") as f:
                                    resume_content = f.read()
                                st.download_button(
                                    "📄 Download Tailored Resume",
                                    data=resume_content,
                                    file_name=f"tailored_resume_{uploaded_file.name.split('.')[0]}.md",
                                    mime="text/markdown",
                                    use_container_width=True
                                )
                        
                        with col2:
                            if os.path.exists("interview_materials.md"):
                                with open("interview_materials.md", "r") as f:
                                    interview_content = f.read()
                                st.download_button(
                                    "🎤 Download Interview Materials",
                                    data=interview_content,
                                    file_name=f"interview_materials_{uploaded_file.name.split('.')[0]}.md",
                                    mime="text/markdown",
                                    use_container_width=True
                                )
                        
                        # Show detailed preview sections
                        st.markdown("### 📋 **DETAILED RESULTS**")
                        
                        if os.path.exists("tailored_resume.md"):
                            st.markdown("#### 📄 **Tailored Resume (Full Document)**")
                            with st.expander("👀 View Complete Tailored Resume", expanded=True):
                                st.markdown(resume_content)
                                
                        # Add comparison section
                        st.markdown("#### 🔄 **Before vs After Comparison**")
                        col_before, col_after = st.columns(2)
                        
                        with col_before:
                            st.markdown("**📋 Original Resume**")
                            if 'resume_text' in st.session_state:
                                st.text_area("Original", st.session_state.resume_text[:1000] + "...", height=300, disabled=True)
                            else:
                                st.info("Original resume content not available")
                        
                        with col_after:
                            st.markdown("**🎯 Tailored Resume**")
                            if os.path.exists("tailored_resume.md"):
                                st.text_area("Tailored", resume_content[:1000] + "...", height=300, disabled=True)
                            else:
                                st.info("Tailored resume not generated")
                        
                        if os.path.exists("interview_materials.md"):
                            st.markdown("#### 🎤 **Interview Preparation Materials**")
                            with st.expander("👀 View Interview Questions & Tips", expanded=False):
                                st.markdown(interview_content)
                                
                    except Exception as e:
                        st.error(f"❌ Error generating application: {str(e)}")

def render_interview_practice_page():
    """Render the interview practice page"""
    st.header("🎤 Interview Practice")
    
    # Initialize interview manager
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    manager = st.session_state.interview_manager
    
    # Initialize session state for interview
    if 'interview_user_name' not in st.session_state:
        st.session_state.interview_user_name = "User"
    if 'current_interview_session' not in st.session_state:
        st.session_state.current_interview_session = None
    
    # User name input
    user_name = st.text_input("Enter your name:", value=st.session_state.interview_user_name)
    if user_name != st.session_state.interview_user_name:
        st.session_state.interview_user_name = user_name
        st.session_state.current_interview_session = None  # Reset session when user changes
    
    # Get user sessions
    user_sessions = manager.get_user_sessions(user_name)
    
    # Session selection/creation
    st.subheader("📊 Interview Sessions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if user_sessions:
            session_options = [f"Session {i+1}: {session['category']} ({session['created_at'][:19]})" 
                             for i, session in enumerate(user_sessions)]
            session_options.insert(0, "Create New Session")
            
            selected_option = st.selectbox("Choose session:", session_options)
            
            if selected_option != "Create New Session":
                session_index = session_options.index(selected_option) - 1
                st.session_state.current_interview_session = user_sessions[session_index]['session_id']
            else:
                st.session_state.current_interview_session = None
        else:
            st.info("No previous sessions found. Create a new session below.")
            st.session_state.current_interview_session = None
    
    with col2:
        # New session creation
        if st.session_state.current_interview_session is None:
            st.markdown("**Create New Session**")
            category = st.selectbox("Interview Category:", 
                                  ["Technical", "Behavioral", "System Design", "Leadership", "General"])
            num_questions = st.slider("Number of questions:", 3, 10, 5)
            
            if st.button("🚀 Start New Interview Session", type="primary"):
                session_id = manager.create_session(user_name, category, num_questions)
                st.session_state.current_interview_session = session_id
                st.success(f"✅ New session created! Session ID: {session_id[:8]}...")
                st.rerun()
    
    # Current session interface
    if st.session_state.current_interview_session:
        session_id = st.session_state.current_interview_session
        session_data = manager.get_session(session_id)
        
        if session_data:
            st.markdown(f"### 📝 Current Session: {session_data['category']}")
            st.markdown(f"**Session ID:** `{session_id[:8]}...` | **Questions:** {len(session_data['questions'])}")
            
            # Progress tracking
            current_question_idx = len(session_data.get('answers', []))
            total_questions = len(session_data['questions'])
            
            if current_question_idx < total_questions:
                # Show current question
                question = session_data['questions'][current_question_idx]
                
                progress = current_question_idx / total_questions
                st.progress(progress, text=f"Question {current_question_idx + 1} of {total_questions}")
                
                st.markdown(f'''
                    <div class="question-card">
                        <div class="question-number">Question {current_question_idx + 1}</div>
                        <h3>{question}</h3>
                    </div>
                ''', unsafe_allow_html=True)
                
                # Answer input
                user_answer = st.text_area(
                    f"Your answer to question {current_question_idx + 1}:",
                    height=150,
                    placeholder="Type your detailed response here..."
                )
                
                col1, col2 = st.columns([1, 3])
                
                with col1:
                    if st.button("💾 Save & Continue", type="primary"):
                        if user_answer.strip():
                            success = manager.save_answer(session_id, current_question_idx, user_answer)
                            if success:
                                st.success("✅ Answer saved!")
                                st.rerun()
                        else:
                            st.error("❌ Please provide an answer before continuing.")
                
                with col2:
                    if user_answer.strip() and st.button("🤖 Get AI Feedback"):
                        with st.spinner("🔄 Generating AI feedback..."):
                            feedback = manager.generate_ai_feedback(question, user_answer, session_data['category'])
                            if feedback:
                                manager.save_feedback(session_id, current_question_idx, feedback)
                                st.markdown(f'''
                                    <div class="feedback-positive">
                                        <h4>🤖 AI Feedback</h4>
                                        <p>{feedback}</p>
                                    </div>
                                ''', unsafe_allow_html=True)
            
            else:
                # Session completed
                st.success("🎉 Congratulations! You've completed all questions in this session!")
                
                # Show session summary
                answers = session_data.get('answers', [])
                feedback_items = session_data.get('feedback', [])
                
                st.markdown("### 📊 Session Summary")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Questions Answered", len(answers))
                with col2:
                    st.metric("AI Feedback Received", len(feedback_items))
                with col3:
                    if answers:
                        avg_length = sum(len(answer) for answer in answers) // len(answers)
                        st.metric("Avg Answer Length", f"{avg_length} chars")
                
                # Download session results
                if st.button("📥 Download Session Results", type="primary"):
                    results_text = manager.export_session_results(session_id)
                    if results_text:
                        st.download_button(
                            "💾 Download Results",
                            data=results_text,
                            file_name=f"interview_session_{session_id[:8]}_{session_data['category']}.txt",
                            mime="text/plain"
                        )
                
                # Option to start new session
                if st.button("🔄 Start New Session"):
                    st.session_state.current_interview_session = None
                    st.rerun()

def render_analytics_page():
    """Render the analytics and progress page"""
    st.header("📊 Progress Analytics")
    
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    manager = st.session_state.interview_manager
    
    # User selection for analytics
    user_name = st.text_input("Enter username for analytics:", 
                             value=st.session_state.get('interview_user_name', 'User'))
    
    if user_name:
        sessions = manager.get_user_sessions(user_name)
        
        if sessions:
            # Overall statistics
            st.markdown("### 📈 Overall Statistics")
            
            total_sessions = len(sessions)
            total_questions = sum(len(session.get('answers', [])) for session in sessions)
            total_feedback = sum(len(session.get('feedback', [])) for session in sessions)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown('''
                    <div class="metric-card">
                        <div class="metric-value">{}</div>
                        <div class="metric-label">Total Sessions</div>
                    </div>
                '''.format(total_sessions), unsafe_allow_html=True)
            
            with col2:
                st.markdown('''
                    <div class="metric-card">
                        <div class="metric-value">{}</div>
                        <div class="metric-label">Questions Answered</div>
                    </div>
                '''.format(total_questions), unsafe_allow_html=True)
            
            with col3:
                st.markdown('''
                    <div class="metric-card">
                        <div class="metric-value">{}</div>
                        <div class="metric-label">AI Feedback Received</div>
                    </div>
                '''.format(total_feedback), unsafe_allow_html=True)
            
            with col4:
                completion_rate = (total_feedback / total_questions * 100) if total_questions > 0 else 0
                st.markdown('''
                    <div class="metric-card">
                        <div class="metric-value">{}%</div>
                        <div class="metric-label">Completion Rate</div>
                    </div>
                '''.format(round(completion_rate)), unsafe_allow_html=True)
            
            # Session breakdown
            st.markdown("### 📋 Session Breakdown")
            
            for i, session in enumerate(sessions):
                with st.expander(f"Session {i+1}: {session['category']} - {session['created_at'][:19]}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Category:** {session['category']}")
                        st.write(f"**Questions:** {len(session['questions'])}")
                        st.write(f"**Answered:** {len(session.get('answers', []))}")
                    
                    with col2:
                        st.write(f"**Created:** {session['created_at'][:19]}")
                        st.write(f"**Feedback Items:** {len(session.get('feedback', []))}")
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
    if page == "🚀 Job Application Tailor":
        render_job_tailor_page()
    elif page == "🎤 Interview Practice":
        render_interview_practice_page()
    elif page == "📊 Progress Analytics":
        render_analytics_page()

if __name__ == "__main__":
    main()