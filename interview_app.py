import streamlit as st
import time
from interview_manager import InterviewPracticeManager
from interview_analytics import (
    render_session_analytics, render_progress_tracking, 
    render_feedback_summary, render_comparison_analytics,
    render_improvement_suggestions, render_export_options
)

def main():
    """Main interview practice application"""
    
    # Page config
    st.set_page_config(
        page_title="AI Interview Practice Platform",
        page_icon="🎤",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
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
        }
        
        .interview-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid #e1e5e9;
            margin: 1rem 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .question-card {
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            margin: 1rem 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .timer-display {
            font-size: 1.5rem;
            font-weight: bold;
            text-align: center;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
        }
        
        .timer-running {
            background: linear-gradient(45deg, #ff6b6b, #ffa500);
            color: white;
        }
        
        .timer-stopped {
            background: linear-gradient(45deg, #51cf66, #69db7c);
            color: white;
        }
        
        .stButton > button {
            width: 100%;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
            font-weight: 500;
        }
        
        .sidebar .stSelectbox > div > div {
            background-color: #f8f9fa;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "interview_manager" not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = None
    
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""
    
    if "timer_start" not in st.session_state:
        st.session_state.timer_start = None
    
    if "timer_running" not in st.session_state:
        st.session_state.timer_running = False
    
    manager = st.session_state.interview_manager
    
    # Header
    st.markdown('<h1 class="main-header">🎤 AI Interview Practice Platform</h1>', unsafe_allow_html=True)
    st.markdown("Practice interviews with AI-powered feedback and analytics")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    app_mode = st.sidebar.selectbox(
        "Choose Mode",
        ["🏠 Home", "🎯 Practice Interview", "📊 Analytics", "📚 My Sessions", "⚙️ Settings"]
    )
    
    # User identification
    if not st.session_state.user_name:
        with st.sidebar:
            st.subheader("👤 User Profile")
            user_name = st.text_input("Enter your name:", placeholder="John Doe")
            if st.button("Set Profile") and user_name.strip():
                st.session_state.user_name = user_name.strip()
                st.success(f"Welcome, {user_name}!")
                st.rerun()
    else:
        st.sidebar.success(f"👤 Logged in as: {st.session_state.user_name}")
        if st.sidebar.button("Change User"):
            st.session_state.user_name = ""
            st.session_state.current_session_id = None
            st.rerun()
    
    # Main content based on mode
    if app_mode == "🏠 Home":
        render_home_page(manager)
    elif app_mode == "🎯 Practice Interview":
        render_practice_page(manager)
    elif app_mode == "📊 Analytics":
        render_analytics_page(manager)
    elif app_mode == "📚 My Sessions":
        render_sessions_page(manager)
    elif app_mode == "⚙️ Settings":
        render_settings_page(manager)

def render_home_page(manager):
    """Render the home page with overview and quick start"""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        <div class="interview-card">
            <h2>🚀 Welcome to AI Interview Practice</h2>
            <p>Improve your interview skills with personalized AI feedback and detailed analytics.</p>
            
            <h3>✨ Features</h3>
            <ul>
                <li>🎯 <strong>Structured Practice:</strong> Choose from behavioral, technical, leadership, and communication questions</li>
                <li>🤖 <strong>AI Feedback:</strong> Get detailed, constructive feedback on every answer</li>
                <li>📊 <strong>Progress Tracking:</strong> Monitor your improvement over time</li>
                <li>⏱️ <strong>Realistic Timing:</strong> Practice with real interview time constraints</li>
                <li>📈 <strong>Analytics:</strong> Understand your strengths and areas for improvement</li>
                <li>📤 <strong>Export Reports:</strong> Download your session data and feedback</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Quick stats
        if st.session_state.user_name:
            user_sessions = manager.get_user_sessions(st.session_state.user_name)
            
            st.markdown("### 📊 Your Stats")
            
            if user_sessions:
                total_sessions = len(user_sessions)
                total_questions = sum(len(s.get("questions", [])) for s in user_sessions)
                total_answers = sum(len([a for a in s.get("answers", []) if a]) for s in user_sessions)
                
                st.metric("Total Sessions", total_sessions)
                st.metric("Questions Practiced", total_questions)
                st.metric("Answers Given", total_answers)
                
                # Recent activity
                if user_sessions:
                    recent_session = user_sessions[0]  # Most recent
                    st.write("**Recent Activity:**")
                    st.write(f"• {recent_session.get('category', 'Unknown')} interview")
                    
                    try:
                        import datetime
                        start_time = datetime.datetime.fromisoformat(recent_session["start_time"])
                        days_ago = (datetime.datetime.now() - start_time).days
                        if days_ago == 0:
                            st.write("• Today")
                        elif days_ago == 1:
                            st.write("• Yesterday")
                        else:
                            st.write(f"• {days_ago} days ago")
                    except:
                        pass
            else:
                st.info("No sessions yet. Start practicing to see your stats!")
        
        # Quick start section
        st.markdown("### 🎯 Quick Start")
        
        categories = manager.get_categories()
        if categories:
            category_names = [cat["name"] for cat in categories]
            selected_category = st.selectbox("Choose Category:", category_names)
            
            if st.button("🚀 Start Practice Session", type="primary"):
                if st.session_state.user_name:
                    st.session_state.selected_category = selected_category
                    st.switch_page("practice_page")  # Would need to implement this
                else:
                    st.warning("Please set your user profile first!")

def render_practice_page(manager):
    """Render the interview practice page"""
    
    if not st.session_state.user_name:
        st.warning("Please set your user profile in the sidebar first!")
        return
    
    # Check if we have an active session
    current_session = None
    if st.session_state.current_session_id:
        current_session = manager.load_session(st.session_state.current_session_id)
    
    if not current_session:
        # Start new session
        render_new_session_setup(manager)
    else:
        # Continue existing session
        render_active_session(manager, current_session)

def render_new_session_setup(manager):
    """Render new session setup"""
    
    st.subheader("🎯 Start New Interview Practice Session")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Category selection
        categories = manager.get_categories()
        if not categories:
            st.error("No question categories available!")
            return
        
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
        
        st.markdown(f"""
        <div class="question-card">
            <h4>📋 {category_data['name']} Questions</h4>
            <p><strong>Description:</strong> {category_data['description']}</p>
            <p><strong>Difficulty:</strong> {category_data['difficulty'].title()}</p>
            <p><strong>Available Questions:</strong> {len(category_data['questions'])}</p>
        </div>
        """, unsafe_allow_html=True)
    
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
        
        # Preview some questions
        st.markdown("### 👀 Sample Questions")
        sample_questions = category_data['questions'][:3]
        for i, q in enumerate(sample_questions, 1):
            st.write(f"{i}. {q['question']}")
    
    # Start session button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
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

def render_active_session(manager, session_data):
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
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
        <div class="question-card">
            <h3>Question {current_question_index + 1}</h3>
            <h4>{current_question['question']}</h4>
            <p><strong>Focus Areas:</strong> {', '.join(current_question.get('focus_areas', []))}</p>
            <p><strong>Recommended Structure:</strong> {current_question.get('ideal_structure', 'Clear and structured response')}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Timer
        if st.session_state.get("show_timer", True):
            time_limit = current_question.get("time_limit", 120)
            render_timer(time_limit)
    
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
        placeholder="Share your experience using the STAR method (Situation, Task, Action, Result) or other structured approach..."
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
            if st.button("⏮️ Previous Question"):
                session_data["current_question_index"] = current_question_index - 1
                manager.save_session(session_data)
                st.rerun()
    
    with col4:
        if st.button("🏁 Finish Session"):
            # Save current answer if provided
            if answer_text.strip():
                manager.save_answer(
                    st.session_state.current_session_id,
                    current_question_index,
                    answer_text
                )
            
            # Mark session as completed
            session_data["completed"] = True
            session_data["end_time"] = time.time()
            manager.save_session(session_data)
            st.success("Session completed!")
            time.sleep(1)
            st.rerun()
    
    # Show feedback if answer is saved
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

def render_timer(time_limit):
    """Render countdown timer"""
    
    # Initialize timer
    if not st.session_state.timer_running and st.button("⏱️ Start Timer"):
        st.session_state.timer_start = time.time()
        st.session_state.timer_running = True
        st.rerun()
    
    if st.session_state.timer_running:
        # Calculate remaining time
        elapsed = time.time() - st.session_state.timer_start
        remaining = max(0, time_limit - elapsed)
        
        minutes = int(remaining // 60)
        seconds = int(remaining % 60)
        
        # Timer display
        if remaining > 0:
            st.markdown(f"""
            <div class="timer-display timer-running">
                ⏱️ {minutes:02d}:{seconds:02d}
            </div>
            """, unsafe_allow_html=True)
            
            # Auto-refresh every second
            time.sleep(1)
            st.rerun()
        else:
            # Time's up
            st.markdown("""
            <div class="timer-display timer-stopped">
                ⏰ Time's Up!
            </div>
            """, unsafe_allow_html=True)
            st.session_state.timer_running = False
    
    # Stop timer button
    if st.session_state.timer_running and st.button("⏹️ Stop Timer"):
        st.session_state.timer_running = False
        st.rerun()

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
    
    # Detailed analytics
    render_session_analytics(session_data, stats)
    render_feedback_summary(session_data)
    render_improvement_suggestions(session_data)
    render_export_options(manager, session_data["session_id"])
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Start New Session"):
            st.session_state.current_session_id = None
            st.rerun()
    
    with col2:
        if st.button("📊 View Analytics"):
            st.switch_page("analytics_page")  # Would need to implement
    
    with col3:
        if st.button("📚 My Sessions"):
            st.switch_page("sessions_page")  # Would need to implement

def render_analytics_page(manager):
    """Render analytics page"""
    
    if not st.session_state.user_name:
        st.warning("Please set your user profile first!")
        return
    
    st.header("📊 Interview Analytics")
    
    user_sessions = manager.get_user_sessions(st.session_state.user_name)
    
    if not user_sessions:
        st.info("No interview sessions found. Complete some interviews to see analytics!")
        return
    
    # Render different analytics views
    tab1, tab2, tab3 = st.tabs(["📈 Progress Tracking", "🔄 Performance Comparison", "💡 Insights"])
    
    with tab1:
        render_progress_tracking(manager, st.session_state.user_name)
    
    with tab2:
        render_comparison_analytics(manager, user_sessions)
    
    with tab3:
        # Aggregate insights across all sessions
        st.subheader("🧠 Overall Insights")
        
        total_questions = sum(len(s.get("questions", [])) for s in user_sessions)
        total_answers = sum(len([a for a in s.get("answers", []) if a]) for s in user_sessions)
        
        all_scores = []
        for session in user_sessions:
            for feedback in session.get("feedback", []):
                if feedback and isinstance(feedback, dict) and "score" in feedback:
                    all_scores.append(feedback["score"])
        
        if all_scores:
            avg_score = sum(all_scores) / len(all_scores)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Questions Practiced", total_questions)
            
            with col2:
                st.metric("Overall Average Score", f"{avg_score:.1f}/5")
            
            with col3:
                improvement = "📈" if len(user_sessions) > 1 else "🎯"
                st.metric("Sessions Completed", len(user_sessions), delta=improvement)

def render_sessions_page(manager):
    """Render sessions history page"""
    
    if not st.session_state.user_name:
        st.warning("Please set your user profile first!")
        return
    
    st.header("📚 My Interview Sessions")
    
    user_sessions = manager.get_user_sessions(st.session_state.user_name)
    
    if not user_sessions:
        st.info("No interview sessions found. Start practicing to build your history!")
        return
    
    # Session list
    for i, session in enumerate(user_sessions):
        stats = manager.calculate_session_stats(session)
        
        with st.expander(
            f"Session {i+1}: {session.get('category', 'Unknown')} - {stats['completion_rate']:.1f}% Complete",
            expanded=False
        ):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                try:
                    import datetime
                    start_time = datetime.datetime.fromisoformat(session["start_time"])
                    st.write(f"**Date:** {start_time.strftime('%Y-%m-%d %H:%M')}")
                except:
                    st.write(f"**Date:** Unknown")
                
                st.write(f"**Category:** {session.get('category', 'Unknown')}")
                st.write(f"**Questions:** {stats['answered_questions']}/{stats['total_questions']}")
                
                if stats['average_score'] > 0:
                    st.write(f"**Average Score:** {stats['average_score']:.1f}/5")
                
                st.write(f"**Status:** {'Completed' if session.get('completed') else 'In Progress'}")
            
            with col2:
                if st.button(f"📊 View Details", key=f"view_{session['session_id']}"):
                    st.session_state.current_session_id = session['session_id']
                    # Would redirect to session detail view
                
                if not session.get('completed'):
                    if st.button(f"▶️ Continue", key=f"continue_{session['session_id']}"):
                        st.session_state.current_session_id = session['session_id']
                        st.switch_page("practice_page")  # Would need to implement

def render_settings_page(manager):
    """Render settings and configuration page"""
    
    st.header("⚙️ Settings & Configuration")
    
    # API Configuration
    st.subheader("🔑 API Configuration")
    
    with st.expander("OpenAI API Settings", expanded=True):
        current_key = "***" if manager.openai_client else "Not Set"
        st.write(f"**Current API Key:** {current_key}")
        
        if not manager.openai_client:
            st.warning("OpenAI API key not configured. AI feedback will not be available.")
            st.info("Please set your OPENAI_API_KEY environment variable.")
        else:
            st.success("✅ OpenAI API configured successfully")
    
    # Question Bank Management
    st.subheader("📚 Question Bank Management")
    
    categories = manager.get_categories()
    
    if categories:
        st.write(f"**Total Categories:** {len(categories)}")
        
        category_summary = []
        for cat in categories:
            category_summary.append({
                "Category": cat["name"],
                "Questions": len(cat.get("questions", [])),
                "Difficulty": cat.get("difficulty", "Unknown").title(),
                "Description": cat.get("description", "")
            })
        
        import pandas as pd
        df = pd.DataFrame(category_summary)
        st.dataframe(df, use_container_width=True)
    
    # Data Management
    st.subheader("💾 Data Management")
    
    if st.session_state.user_name:
        user_sessions = manager.get_user_sessions(st.session_state.user_name)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Your Sessions:** {len(user_sessions)}")
            if user_sessions:
                total_size = sum(
                    len(str(session)) for session in user_sessions
                )
                st.write(f"**Data Size:** ~{total_size // 1024}KB")
        
        with col2:
            if user_sessions and st.button("🗑️ Clear All My Data"):
                if st.checkbox("I understand this will delete all my session data"):
                    # Would implement data deletion
                    st.warning("Data deletion not implemented in demo")
    
    # App Information
    st.subheader("ℹ️ About")
    
    st.markdown("""
    **AI Interview Practice Platform** - Version 1.0
    
    This application helps you practice interview skills with AI-powered feedback.
    
    **Features:**
    - Multiple question categories
    - Real-time AI feedback
    - Progress tracking and analytics
    - Session export capabilities
    
    **Built with:**
    - Streamlit for the web interface
    - OpenAI GPT-4 for AI feedback
    - Plotly for data visualization
    """)

if __name__ == "__main__":
    main()