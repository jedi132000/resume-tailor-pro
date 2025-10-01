import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List
import datetime

def render_session_analytics(session_data: Dict, stats: Dict):
    """Render analytics and visualizations for a session"""
    
    st.subheader("📊 Session Analytics")
    
    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Completion Rate",
            f"{stats['completion_rate']:.1f}%",
            delta=None
        )
    
    with col2:
        st.metric(
            "Average Score",
            f"{stats['average_score']:.1f}/5" if stats['average_score'] > 0 else "N/A",
            delta=None
        )
    
    with col3:
        st.metric(
            "Questions Answered",
            f"{stats['answered_questions']}/{stats['total_questions']}",
            delta=None
        )
    
    with col4:
        st.metric(
            "Time Spent",
            stats['time_spent'],
            delta=None
        )
    
    # Score distribution chart
    if session_data.get("feedback"):
        scores = []
        question_labels = []
        
        for i, feedback in enumerate(session_data["feedback"]):
            if feedback and isinstance(feedback, dict) and "score" in feedback:
                scores.append(feedback["score"])
                question_labels.append(f"Q{i+1}")
        
        if scores:
            col1, col2 = st.columns(2)
            
            with col1:
                # Individual question scores
                fig_scores = px.bar(
                    x=question_labels,
                    y=scores,
                    title="Score by Question",
                    labels={"x": "Question", "y": "Score (1-5)"},
                    color=scores,
                    color_continuous_scale="RdYlGn"
                )
                fig_scores.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig_scores, use_container_width=True)
            
            with col2:
                # Score distribution pie chart
                score_counts = pd.Series(scores).value_counts().sort_index()
                fig_pie = px.pie(
                    values=score_counts.values,
                    names=[f"Score {i}" for i in score_counts.index],
                    title="Score Distribution"
                )
                fig_pie.update_layout(height=400)
                st.plotly_chart(fig_pie, use_container_width=True)

def render_progress_tracking(manager, user_name: str):
    """Render user progress tracking and analytics"""
    
    st.subheader("📈 Your Progress Over Time")
    
    # Get user sessions
    sessions = manager.get_user_sessions(user_name)
    
    if not sessions:
        st.info("No previous sessions found. Complete some interviews to see your progress!")
        return
    
    # Prepare data for visualization
    session_data = []
    for session in sessions:
        stats = manager.calculate_session_stats(session)
        
        try:
            start_time = datetime.datetime.fromisoformat(session["start_time"])
        except:
            continue
            
        session_data.append({
            "Date": start_time.date(),
            "Category": session.get("category", "Unknown"),
            "Average Score": stats["average_score"] if stats["average_score"] > 0 else None,
            "Completion Rate": stats["completion_rate"],
            "Questions Answered": stats["answered_questions"],
            "Session ID": session["session_id"][:8]  # Short ID for display
        })
    
    if not session_data:
        st.info("No completed sessions with scores available.")
        return
    
    df = pd.DataFrame(session_data)
    
    # Progress over time chart
    col1, col2 = st.columns(2)
    
    with col1:
        # Score progression
        if "Average Score" in df.columns and df["Average Score"].notna().any():
            fig_progress = px.line(
                df,
                x="Date",
                y="Average Score",
                color="Category",
                title="Score Progress Over Time",
                markers=True
            )
            fig_progress.update_layout(height=400)
            fig_progress.update_yaxis(range=[0, 5])
            st.plotly_chart(fig_progress, use_container_width=True)
    
    with col2:
        # Category performance
        category_stats = df.groupby("Category").agg({
            "Average Score": "mean",
            "Completion Rate": "mean",
            "Questions Answered": "sum"
        }).reset_index()
        
        fig_category = px.bar(
            category_stats,
            x="Category",
            y="Average Score",
            title="Average Score by Category",
            color="Average Score",
            color_continuous_scale="RdYlGn"
        )
        fig_category.update_layout(height=400, showlegend=False)
        fig_category.update_yaxis(range=[0, 5])
        st.plotly_chart(fig_category, use_container_width=True)
    
    # Detailed session history
    st.subheader("📋 Session History")
    
    # Add some formatting to the dataframe
    display_df = df.copy()
    if "Average Score" in display_df.columns:
        display_df["Average Score"] = display_df["Average Score"].apply(
            lambda x: f"{x:.1f}" if pd.notna(x) else "N/A"
        )
    display_df["Completion Rate"] = display_df["Completion Rate"].apply(
        lambda x: f"{x:.1f}%"
    )
    
    st.dataframe(display_df, use_container_width=True)

def render_feedback_summary(session_data: Dict):
    """Render a summary of AI feedback for the session"""
    
    st.subheader("🎯 Detailed Feedback Summary")
    
    feedback_list = session_data.get("feedback", [])
    questions = session_data.get("questions", [])
    
    if not feedback_list or not any(feedback_list):
        st.info("No feedback available for this session.")
        return
    
    # Overall feedback patterns
    all_feedback_text = []
    scores = []
    
    for i, feedback in enumerate(feedback_list):
        if feedback and isinstance(feedback, dict):
            if "raw_feedback" in feedback:
                all_feedback_text.append(feedback["raw_feedback"])
            if "score" in feedback:
                scores.append(feedback["score"])
    
    # Show individual question feedback
    for i, (question, feedback) in enumerate(zip(questions, feedback_list)):
        if feedback and isinstance(feedback, dict) and not feedback.get("error"):
            with st.expander(f"Question {i+1}: Feedback & Analysis", expanded=False):
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Question:** {question.get('question', '')}")
                    
                    answer = session_data.get("answers", [None] * (i + 1))[i]
                    if answer and isinstance(answer, dict):
                        st.write(f"**Your Answer:** {answer.get('text', 'No answer provided')}")
                    
                with col2:
                    score = feedback.get("score", 0)
                    score_color = "🟢" if score >= 4 else "🟡" if score >= 3 else "🔴"
                    st.metric("Score", f"{score}/5 {score_color}")
                
                st.write("**AI Feedback:**")
                st.write(feedback.get("raw_feedback", "No feedback available"))
                
                # Show focus areas
                focus_areas = question.get("focus_areas", [])
                if focus_areas:
                    st.write(f"**Key Focus Areas:** {', '.join(focus_areas)}")

def render_comparison_analytics(manager, user_sessions: List[Dict]):
    """Render analytics comparing performance across sessions"""
    
    st.subheader("🔄 Performance Comparison")
    
    if len(user_sessions) < 2:
        st.info("Complete at least 2 sessions to see performance comparisons.")
        return
    
    # Prepare comparison data
    comparison_data = []
    
    for session in user_sessions[-10:]:  # Last 10 sessions
        stats = manager.calculate_session_stats(session)
        
        try:
            start_time = datetime.datetime.fromisoformat(session["start_time"])
            date_str = start_time.strftime("%Y-%m-%d")
        except:
            date_str = "Unknown"
        
        comparison_data.append({
            "Session": f"{date_str}\n({session.get('category', 'Unknown')})",
            "Average Score": stats["average_score"] if stats["average_score"] > 0 else 0,
            "Completion Rate": stats["completion_rate"],
            "Questions Answered": stats["answered_questions"],
            "Category": session.get("category", "Unknown")
        })
    
    if not comparison_data:
        st.info("No data available for comparison.")
        return
    
    df_comparison = pd.DataFrame(comparison_data)
    
    # Multi-metric comparison chart
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Average Score Trend", "Completion Rate Trend", 
                       "Questions Answered", "Category Distribution"),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"type": "pie"}]]
    )
    
    # Score trend
    fig.add_trace(
        go.Scatter(x=df_comparison["Session"], y=df_comparison["Average Score"],
                  mode='lines+markers', name="Avg Score", line=dict(color="green")),
        row=1, col=1
    )
    
    # Completion rate trend
    fig.add_trace(
        go.Scatter(x=df_comparison["Session"], y=df_comparison["Completion Rate"],
                  mode='lines+markers', name="Completion %", line=dict(color="blue")),
        row=1, col=2
    )
    
    # Questions answered bar chart
    fig.add_trace(
        go.Bar(x=df_comparison["Session"], y=df_comparison["Questions Answered"],
               name="Questions", marker_color="orange"),
        row=2, col=1
    )
    
    # Category distribution pie chart
    category_counts = df_comparison["Category"].value_counts()
    fig.add_trace(
        go.Pie(labels=category_counts.index, values=category_counts.values,
               name="Categories"),
        row=2, col=2
    )
    
    fig.update_layout(height=800, showlegend=False, title_text="Performance Overview")
    fig.update_yaxes(range=[0, 5], row=1, col=1)
    fig.update_yaxes(range=[0, 100], row=1, col=2)
    
    st.plotly_chart(fig, use_container_width=True)

def render_improvement_suggestions(session_data: Dict):
    """Render personalized improvement suggestions based on session data"""
    
    st.subheader("💡 Personalized Improvement Suggestions")
    
    feedback_list = session_data.get("feedback", [])
    questions = session_data.get("questions", [])
    
    if not feedback_list or not any(feedback_list):
        st.info("Complete more questions with answers to receive improvement suggestions.")
        return
    
    # Analyze patterns in feedback
    scores = []
    low_scoring_areas = []
    category = session_data.get("category", "")
    
    for i, feedback in enumerate(feedback_list):
        if feedback and isinstance(feedback, dict) and "score" in feedback:
            score = feedback["score"]
            scores.append(score)
            
            if score < 3:  # Low score
                question = questions[i] if i < len(questions) else {}
                focus_areas = question.get("focus_areas", [])
                low_scoring_areas.extend(focus_areas)
    
    if not scores:
        st.info("No scored responses available for analysis.")
        return
    
    avg_score = sum(scores) / len(scores)
    
    # Generate suggestions
    suggestions = []
    
    # Score-based suggestions
    if avg_score < 2.5:
        suggestions.append({
            "type": "critical",
            "title": "Focus on Answer Structure",
            "description": "Your responses could benefit from better structure. Try using the STAR method (Situation, Task, Action, Result) for behavioral questions.",
            "action": "Practice organizing your thoughts before answering. Write out 2-3 STAR examples for common scenarios."
        })
    elif avg_score < 3.5:
        suggestions.append({
            "type": "improvement",
            "title": "Add More Specific Details",
            "description": "Good foundation! Add more specific examples and quantifiable results to strengthen your answers.",
            "action": "For each example you use, include at least one specific metric or outcome."
        })
    else:
        suggestions.append({
            "type": "polish",
            "title": "Excellent Work!",
            "description": "You're doing great! Focus on fine-tuning your delivery and adding more impactful details.",
            "action": "Practice your best examples until you can deliver them smoothly and confidently."
        })
    
    # Category-specific suggestions
    category_suggestions = {
        "Behavioral": [
            "Practice more STAR format examples",
            "Prepare stories that demonstrate growth and learning",
            "Focus on quantifiable results and impacts"
        ],
        "Technical": [
            "Explain concepts clearly with examples",
            "Discuss trade-offs and alternative approaches",
            "Include real-world implementation details"
        ],
        "Leadership": [
            "Emphasize people management and team dynamics",
            "Discuss decision-making processes",
            "Include examples of influence and motivation"
        ],
        "Problem Solving": [
            "Walk through your thought process step-by-step",
            "Discuss multiple solution approaches",
            "Explain how you validate and test solutions"
        ],
        "Communication": [
            "Practice explaining technical concepts simply",
            "Focus on audience awareness and adaptation",
            "Include examples of successful stakeholder management"
        ]
    }
    
    if category in category_suggestions:
        suggestions.append({
            "type": "category",
            "title": f"{category} Category Tips",
            "description": f"Specific suggestions for {category.lower()} questions:",
            "action": category_suggestions[category]
        })
    
    # Low-scoring area suggestions
    if low_scoring_areas:
        from collections import Counter
        common_weak_areas = Counter(low_scoring_areas).most_common(3)
        
        suggestions.append({
            "type": "focus",
            "title": "Areas Needing Attention",
            "description": f"Focus on improving these areas: {', '.join([area for area, _ in common_weak_areas])}",
            "action": "Practice examples that specifically demonstrate these skills."
        })
    
    # Display suggestions
    for suggestion in suggestions:
        if suggestion["type"] == "critical":
            st.error(f"🚨 **{suggestion['title']}**")
        elif suggestion["type"] == "improvement":
            st.warning(f"⚠️ **{suggestion['title']}**")
        elif suggestion["type"] == "polish":
            st.success(f"✅ **{suggestion['title']}**")
        else:
            st.info(f"💡 **{suggestion['title']}**")
        
        st.write(suggestion["description"])
        
        if isinstance(suggestion["action"], list):
            for action in suggestion["action"]:
                st.write(f"• {action}")
        else:
            st.write(f"**Action:** {suggestion['action']}")
        
        st.write("---")

def render_export_options(manager, session_id: str):
    """Render export options for session data"""
    
    st.subheader("📤 Export Session Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Export as Text"):
            text_data = manager.export_session_data(session_id, "txt")
            if text_data:
                st.download_button(
                    label="Download Text Report",
                    data=text_data,
                    file_name=f"interview_session_{session_id[:8]}.txt",
                    mime="text/plain"
                )
            else:
                st.error("Failed to export as text")
    
    with col2:
        if st.button("📊 Export as CSV"):
            csv_data = manager.export_session_data(session_id, "csv")
            if csv_data:
                st.download_button(
                    label="Download CSV Data",
                    data=csv_data,
                    file_name=f"interview_session_{session_id[:8]}.csv",
                    mime="text/csv"
                )
            else:
                st.error("Failed to export as CSV")
    
    with col3:
        if st.button("🔧 Export as JSON"):
            json_data = manager.export_session_data(session_id, "json")
            if json_data:
                st.download_button(
                    label="Download JSON Data",
                    data=json_data,
                    file_name=f"interview_session_{session_id[:8]}.json",
                    mime="application/json"
                )
            else:
                st.error("Failed to export as JSON")