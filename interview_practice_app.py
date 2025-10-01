import streamlit as st
import time
from interview_manager import InterviewPracticeManager
from interview_analytics import (
    render_session_analytics, 
    render_progress_tracking, 
    render_feedback_summary, 
    render_comparison_analytics, 
    render_improvement_suggestions, 
    render_export_options
)
import datetime

# Configure the page
st.set_page_config(
    page_title="AI Interview Practice Platform",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        line-height: 1.2;
    }
    
    .subtitle {
        font-size: 1.2rem;
        color: #6c757d;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
        border: 1px solid #e9ecef;
        margin-bottom: 1rem;
    }
    
    .question-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 2rem;
        border-radius: 15px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
    }
    
    .timer-display {
        font-size: 1.5rem;
        font-weight: 600;
        color: #dc3545;
        text-align: center;
        padding: 0.5rem;
        background: #fff5f5;
        border-radius: 8px;
        border: 2px solid #fecaca;
    }
    
    .score-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.875rem;
    }
    
    .score-excellent { background: #d1fae5; color: #065f46; }
    .score-good { background: #dbeafe; color: #1e40af; }
    .score-average { background: #fef3c7; color: #92400e; }
    .score-needs-improvement { background: #fecaca; color: #dc2626; }
    .score-poor { background: #fde2e8; color: #be185d; }
    
    .category-tag {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        background: #e0e7ff;
        color: #3730a3;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 500;
        margin: 0.25rem;
    }
    
    .progress-container {
        background: #f1f5f9;
        border-radius: 10px;
        padding: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    if 'current_session_id' not in st.session_state:
        st.session_state.current_session_id = None
    
    if 'current_question_index' not in st.session_state:
        st.session_state.current_question_index = 0
    
    if 'user_name' not in st.session_state:
        st.session_state.user_name = ""
    
    if 'timer_start' not in st.session_state:
        st.session_state.timer_start = None

def render_home_page():
    """Render the home page with session options"""
    
    st.markdown('<h1 class="main-header">🎯 AI Interview Practice Platform</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Master your interview skills with AI-powered feedback and analytics</p>', unsafe_allow_html=True)
    
    # User name input
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        user_name = st.text_input("👤 Your Name", value=st.session_state.user_name, placeholder="Enter your name to track progress")
        if user_name:
            st.session_state.user_name = user_name
    
    if not user_name:
        st.info("👋 Please enter your name to start practicing interviews!")
        return
    
    # Action selection
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🚀 Start New Practice Session")
        st.write("Begin a new interview practice with AI feedback")
        
        # Category selection
        categories = st.session_state.interview_manager.get_categories()
        category_names = [cat["name"] for cat in categories]
        
        if category_names:
            selected_category = st.selectbox("Select Category", category_names)
            
            # Show category info
            category_info = next((cat for cat in categories if cat["name"] == selected_category), None)
            if category_info:
                st.write(f"**Description:** {category_info['description']}")
                st.write(f"**Difficulty:** {category_info['difficulty'].title()}")
                st.write(f"**Available Questions:** {len(category_info['questions'])}")
            
            num_questions = st.slider("Number of Questions", 1, 10, 5)
            
            if st.button("🎯 Start Interview Practice", type="primary", use_container_width=True):
                session_id = st.session_state.interview_manager.create_session(
                    user_name, selected_category, num_questions
                )
                st.session_state.current_session_id = session_id
                st.session_state.current_question_index = 0
                st.success(f"✅ New session started! Session ID: {session_id[:8]}")
                st.rerun()
        else:
            st.error("No question categories available. Please check the questions file.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📊 View Progress & Analytics")
        st.write("Review your past sessions and track improvement")
        
        # Show recent sessions
        user_sessions = st.session_state.interview_manager.get_user_sessions(user_name)
        
        if user_sessions:
            st.write(f"**Total Sessions:** {len(user_sessions)}")
            
            # Show latest session info
            latest_session = user_sessions[0]
            latest_stats = st.session_state.interview_manager.calculate_session_stats(latest_session)
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Last Score", f"{latest_stats['average_score']:.1f}/5" if latest_stats['average_score'] > 0 else "N/A")
            with col_b:
                st.metric("Completion", f"{latest_stats['completion_rate']:.0f}%")
            
            if st.button("📈 View Analytics", use_container_width=True):
                st.session_state.show_analytics = True
                st.rerun()
            
            # Resume session option
            incomplete_sessions = [s for s in user_sessions if not s.get("completed", False)]
            if incomplete_sessions:
                st.write("**Resume Session:**")
                session_to_resume = st.selectbox(
                    "Select session to resume",
                    options=[s["session_id"] for s in incomplete_sessions],
                    format_func=lambda x: f"{x[:8]} - {next(s['category'] for s in incomplete_sessions if s['session_id'] == x)}"
                )
                
                if st.button("🔄 Resume Session", use_container_width=True):
                    st.session_state.current_session_id = session_to_resume
                    # Find current question index
                    session_data = st.session_state.interview_manager.load_session(session_to_resume)
                    answered_count = len([a for a in session_data.get("answers", []) if a])
                    st.session_state.current_question_index = answered_count
                    st.rerun()
        else:
            st.info("No previous sessions found. Start your first interview practice!")
            
            if st.button("📚 View Sample Questions", use_container_width=True):
                st.session_state.show_sample_questions = True
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)

def render_interview_session():
    """Render the active interview practice session"""
    
    session_data = st.session_state.interview_manager.load_session(st.session_state.current_session_id)
    if not session_data:
        st.error("❌ Session not found!")
        st.session_state.current_session_id = None
        st.rerun()
        return
    
    questions = session_data.get("questions", [])
    current_index = st.session_state.current_question_index
    
    # Header with progress
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f'<h2 class="main-header">Interview Practice Session</h2>', unsafe_allow_html=True)
        st.write(f"**Category:** {session_data.get('category', 'Unknown')} | **User:** {session_data.get('user_name', 'Unknown')}")
    
    with col2:
        progress = (current_index / len(questions)) * 100 if questions else 0
        st.metric("Progress", f"{current_index}/{len(questions)}")
        st.progress(progress / 100)
    
    with col3:
        if st.button("🏠 Back to Home"):
            st.session_state.current_session_id = None
            st.session_state.timer_start = None
            st.rerun()
    
    # Check if session is complete
    if current_index >= len(questions):
        render_session_complete(session_data)
        return
    
    # Current question
    current_question = questions[current_index]
    
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.markdown(f"### Question {current_index + 1} of {len(questions)}")
    st.markdown(f"**{current_question.get('question', 'No question text')}**")
    
    # Show question metadata
    col1, col2, col3 = st.columns(3)
    with col1:
        focus_areas = current_question.get('focus_areas', [])
        if focus_areas:
            st.write("**Focus Areas:**")
            for area in focus_areas:
                st.markdown(f'<span class="category-tag">{area}</span>', unsafe_allow_html=True)
    
    with col2:
        time_limit = current_question.get('time_limit', 120)
        st.write(f"**Suggested Time:** {time_limit} seconds")
    
    with col3:
        ideal_structure = current_question.get('ideal_structure', 'Clear response')
        st.write(f"**Ideal Structure:** {ideal_structure}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Timer
    if st.session_state.timer_start is None:
        if st.button("⏰ Start Timer & Begin Answer"):
            st.session_state.timer_start = time.time()
            st.rerun()
    else:
        elapsed = time.time() - st.session_state.timer_start
        time_limit = current_question.get('time_limit', 120)
        remaining = max(0, time_limit - elapsed)
        
        if remaining > 0:
            mins, secs = divmod(int(remaining), 60)
            timer_color = "#dc3545" if remaining < 30 else "#ffc107" if remaining < 60 else "#28a745"
            st.markdown(f'<div class="timer-display" style="color: {timer_color}">⏱️ {mins:02d}:{secs:02d}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="timer-display" style="color: #dc3545">⏰ Time\'s Up!</div>', unsafe_allow_html=True)
    
    # Answer input
    st.markdown("### Your Answer")
    
    # Check if answer already exists
    existing_answer = ""
    if current_index < len(session_data.get("answers", [])):
        answer_data = session_data["answers"][current_index]
        if answer_data and isinstance(answer_data, dict):
            existing_answer = answer_data.get("text", "")
    
    answer = st.text_area(
        "Type your answer here...",
        value=existing_answer,
        height=200,
        placeholder="Think about the STAR method: Situation, Task, Action, Result. Be specific and include measurable outcomes where possible."
    )
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("💾 Save Answer", disabled=not answer.strip()):
            if answer.strip():
                success = st.session_state.interview_manager.save_answer(
                    st.session_state.current_session_id,
                    current_index,
                    answer
                )
                if success:
                    st.success("✅ Answer saved!")
                    time.sleep(1)
                else:
                    st.error("❌ Failed to save answer")
    
    with col2:
        if st.button("➡️ Next Question"):
            if answer.strip():
                st.session_state.interview_manager.save_answer(
                    st.session_state.current_session_id,
                    current_index,
                    answer
                )
            st.session_state.current_question_index += 1
            st.session_state.timer_start = None
            st.rerun()
    
    with col3:
        if st.button("⏭️ Skip Question"):
            st.session_state.current_question_index += 1
            st.session_state.timer_start = None
            st.rerun()
    
    with col4:
        if current_index > 0:
            if st.button("⬅️ Previous Question"):
                st.session_state.current_question_index -= 1
                st.session_state.timer_start = None
                st.rerun()
    
    # Show existing feedback if available
    if current_index < len(session_data.get("feedback", [])):
        feedback = session_data["feedback"][current_index]
        if feedback and isinstance(feedback, dict) and not feedback.get("error"):
            st.markdown("---")
            st.markdown("### 🤖 AI Feedback")
            
            score = feedback.get("score", 0)
            score_class = (
                "score-excellent" if score >= 4.5 else
                "score-good" if score >= 3.5 else
                "score-average" if score >= 2.5 else
                "score-needs-improvement" if score >= 1.5 else
                "score-poor"
            )
            
            st.markdown(f'<span class="{score_class} score-badge">Score: {score}/5</span>', unsafe_allow_html=True)
            
            with st.expander("View Detailed Feedback", expanded=False):
                st.write(feedback.get("raw_feedback", "No feedback available"))

def render_session_complete(session_data):
    """Render session completion page with results"""
    
    st.markdown('<h2 class="main-header">🎉 Session Complete!</h2>', unsafe_allow_html=True)
    
    # Mark session as completed
    session_data["completed"] = True
    session_data["end_time"] = datetime.datetime.now().isoformat()
    st.session_state.interview_manager.save_session(session_data)
    
    # Calculate and display stats
    stats = st.session_state.interview_manager.calculate_session_stats(session_data)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Questions Completed", f"{stats['answered_questions']}/{stats['total_questions']}")
    
    with col2:
        st.metric("Average Score", f"{stats['average_score']:.1f}/5" if stats['average_score'] > 0 else "N/A")
    
    with col3:
        st.metric("Completion Rate", f"{stats['completion_rate']:.1f}%")
    
    with col4:
        st.metric("Time Spent", stats['time_spent'])
    
    # Render analytics
    render_session_analytics(session_data, stats)
    
    # Feedback summary
    render_feedback_summary(session_data)
    
    # Improvement suggestions
    render_improvement_suggestions(session_data)
    
    # Export options
    render_export_options(st.session_state.interview_manager, st.session_state.current_session_id)
    
    # Action buttons
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Start New Session", type="primary", use_container_width=True):
            st.session_state.current_session_id = None
            st.session_state.current_question_index = 0
            st.rerun()
    
    with col2:
        if st.button("📊 View All Analytics", use_container_width=True):
            st.session_state.show_analytics = True
            st.session_state.current_session_id = None
            st.rerun()
    
    with col3:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.session_state.current_session_id = None
            st.session_state.current_question_index = 0
            st.rerun()

def render_analytics_page():
    """Render the analytics and progress tracking page"""
    
    st.markdown('<h2 class="main-header">📊 Your Interview Analytics</h2>', unsafe_allow_html=True)
    
    if not st.session_state.user_name:
        st.warning("Please enter your name on the home page to view analytics.")
        if st.button("🏠 Back to Home"):
            st.session_state.show_analytics = False
            st.rerun()
        return
    
    # Back button
    if st.button("🏠 Back to Home"):
        st.session_state.show_analytics = False
        st.rerun()
    
    # Render analytics components
    user_sessions = st.session_state.interview_manager.get_user_sessions(st.session_state.user_name)
    
    if not user_sessions:
        st.info("No interview sessions found. Complete some interviews to see your analytics!")
        return
    
    # Progress tracking
    render_progress_tracking(st.session_state.interview_manager, st.session_state.user_name)
    
    # Performance comparison
    render_comparison_analytics(st.session_state.interview_manager, user_sessions)
    
    # Session details
    st.subheader("📋 Session Details")
    
    for i, session in enumerate(user_sessions[:5]):  # Show last 5 sessions
        stats = st.session_state.interview_manager.calculate_session_stats(session)
        
        with st.expander(f"Session {i+1}: {session.get('category', 'Unknown')} - {session.get('start_time', 'Unknown')[:10]}", expanded=i==0):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Category:** {session.get('category', 'Unknown')}")
                st.write(f"**Questions:** {stats['answered_questions']}/{stats['total_questions']}")
                st.write(f"**Average Score:** {stats['average_score']:.1f}/5" if stats['average_score'] > 0 else "**Average Score:** N/A")
            
            with col2:
                st.write(f"**Completion:** {stats['completion_rate']:.1f}%")
                st.write(f"**Time Spent:** {stats['time_spent']}")
                st.write(f"**Status:** {'✅ Complete' if session.get('completed', False) else '⏳ In Progress'}")
            
            if st.button(f"📄 View Full Report", key=f"report_{session['session_id']}"):
                # Show full session analytics
                render_session_analytics(session, stats)
                render_feedback_summary(session)

def render_sample_questions():
    """Render sample questions for preview"""
    
    st.markdown('<h2 class="main-header">📚 Sample Interview Questions</h2>', unsafe_allow_html=True)
    
    if st.button("🏠 Back to Home"):
        st.session_state.show_sample_questions = False
        st.rerun()
    
    categories = st.session_state.interview_manager.get_categories()
    
    for category in categories:
        st.subheader(f"{category['name']} Questions")
        st.write(f"**Description:** {category['description']}")
        st.write(f"**Difficulty:** {category['difficulty'].title()}")
        
        questions = category.get('questions', [])
        
        for i, question in enumerate(questions[:3]):  # Show first 3 questions
            with st.expander(f"Sample Question {i+1}", expanded=False):
                st.write(f"**Question:** {question.get('question', '')}")
                st.write(f"**Focus Areas:** {', '.join(question.get('focus_areas', []))}")
                st.write(f"**Ideal Structure:** {question.get('ideal_structure', 'Clear response')}")
                st.write(f"**Time Limit:** {question.get('time_limit', 120)} seconds")
        
        if len(questions) > 3:
            st.info(f"+ {len(questions) - 3} more questions available in this category")
        
        st.markdown("---")

def main():
    """Main application function"""
    
    # Initialize session state
    initialize_session_state()
    
    # Navigation logic
    if hasattr(st.session_state, 'show_analytics') and st.session_state.show_analytics:
        render_analytics_page()
    elif hasattr(st.session_state, 'show_sample_questions') and st.session_state.show_sample_questions:
        render_sample_questions()
    elif st.session_state.current_session_id:
        render_interview_session()
    else:
        render_home_page()

if __name__ == "__main__":
    main()