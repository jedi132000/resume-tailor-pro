#!/usr/bin/env python3
"""
Resume Tailor Pro - Complete Application
A comprehensive resume tailoring and interview practice application
"""

import streamlit as st
import os
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv
import PyPDF2
import docx
import io
import re
import datetime
import json
import time
import uuid
from pathlib import Path
import pandas as pd
from typing import Dict, List, Any
import random

# Load environment variables
load_dotenv()

# =====================================================
# OPENAI INTEGRATION
# =====================================================

def get_openai_api_key():
    """Get OpenAI API key from environment or Streamlit secrets"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets["OPENAI_API_KEY"]
        except:
            pass
    return api_key

def initialize_openai_client():
    """Initialize OpenAI client"""
    try:
        api_key = get_openai_api_key()
        if api_key:
            from openai import OpenAI
            return OpenAI(api_key=api_key)
        return None
    except Exception as e:
        st.error(f"Failed to initialize OpenAI: {e}")
        return None

# =====================================================
# JOB CONTENT VALIDATION
# =====================================================

def validate_job_content(job_description: str) -> dict:
    """Validate the quality of extracted job content"""
    if not job_description or len(job_description.strip()) < 50:
        return {"valid": False, "reason": "Content too short", "score": 0}
    
    content = job_description.lower()
    
    # Check for job-related indicators
    job_indicators = ["responsibilities", "requirements", "qualifications", "experience", 
                     "skills", "role", "position", "job", "duties", "candidate"]
    indicator_count = sum(1 for indicator in job_indicators if indicator in content)
    
    # Check for navigation/website noise
    noise_indicators = ["cookie", "privacy policy", "sign in", "log in", "click here"]
    noise_count = sum(1 for noise in noise_indicators if noise in content)
    
    # Calculate quality score
    content_score = (indicator_count * 10) - (noise_count * 5)
    length_score = min(len(job_description) / 500, 10)
    total_score = content_score + length_score
    
    is_valid = total_score > 15 and indicator_count >= 3
    
    return {
        "valid": is_valid,
        "score": total_score,
        "job_indicators": indicator_count,
        "noise_indicators": noise_count,
        "length": len(job_description),
        "reason": "Good job content" if is_valid else "Low quality - may be webpage navigation"
    }

# =====================================================
# RESUME TAILORING ENGINE
# =====================================================

def extract_job_keywords(job_description: str) -> dict:
    """Extract keywords from job description"""
    validation = validate_job_content(job_description)
    
    # Technical skills patterns
    tech_patterns = [
        r'\b(?:python|java|javascript|typescript|go|rust|c\+\+|c#)\b',
        r'\b(?:kubernetes|k8s|docker|containerization|containers)\b',
        r'\b(?:aws|azure|gcp|cloud|lambda|s3|ec2)\b',
        r'\b(?:terraform|ansible|helm|jenkins|ci/cd)\b',
        r'\b(?:prometheus|grafana|monitoring|observability)\b',
        r'\b(?:microservices|api|rest|graphql)\b',
        r'\b(?:devops|sre|site reliability)\b',
        r'\b(?:linux|unix|windows|bash)\b'
    ]
    
    # Extract technical keywords
    tech_keywords = set()
    for pattern in tech_patterns:
        matches = re.findall(pattern, job_description.lower())
        tech_keywords.update(matches)
    
    # Extract action verbs
    action_verbs = re.findall(r'\b(?:develop|design|implement|manage|lead|create|build|deploy|monitor|optimize|architect|collaborate|maintain)\b', job_description.lower())
    
    return {
        'tech_keywords': list(tech_keywords),
        'action_verbs': list(set(action_verbs)),
        'full_text': job_description,
        'validation': validation
    }

def tailor_resume_with_openai(original_resume: str, job_description: str, aggressiveness_level: int = 8) -> dict:
    """Tailor resume using OpenAI API"""
    client = initialize_openai_client()
    if not client:
        return {"success": False, "error": "OpenAI client not available"}
    
    job_analysis = extract_job_keywords(job_description)
    
    # Create tailoring prompt
    prompt = f"""
    As an expert resume writer and ATS optimization specialist, aggressively tailor this resume to perfectly match the job posting.

    ORIGINAL RESUME:
    {original_resume}

    JOB POSTING:
    {job_description}

    TAILORING INSTRUCTIONS (Aggressiveness Level: {aggressiveness_level}/10):
    - Rewrite bullet points to directly mirror job requirements using exact keywords
    - Add relevant skills and technologies mentioned in the job posting
    - Restructure experience descriptions to highlight matching qualifications
    - Include industry-specific terminology and buzzwords from the posting
    - Optimize for ATS systems by using exact keyword matches
    - Enhance achievements with quantifiable results where possible
    - Maintain professional tone while being highly specific to this role

    Return ONLY the tailored resume content, properly formatted with clear sections.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.3
        )
        
        tailored_content = response.choices[0].message.content.strip()
        return {
            "success": True,
            "tailored_resume": tailored_content,
            "job_analysis": job_analysis
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"OpenAI API error: {str(e)}"
        }

# =====================================================
# FILE PROCESSING
# =====================================================

def extract_text_from_pdf(pdf_file):
    """Extract text from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None

def extract_text_from_docx(docx_file):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(docx_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading DOCX: {e}")
        return None

def extract_text_from_file(uploaded_file):
    """Extract text from uploaded file based on type"""
    file_type = uploaded_file.type
    
    if file_type == "application/pdf":
        return extract_text_from_pdf(uploaded_file)
    elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        return extract_text_from_docx(uploaded_file)
    elif file_type == "text/plain":
        return str(uploaded_file.read(), "utf-8")
    else:
        st.error(f"Unsupported file type: {file_type}")
        return None

# =====================================================
# INTERVIEW PRACTICE SYSTEM
# =====================================================

class InterviewPracticeManager:
    """Manages interview practice sessions and AI feedback"""
    
    def __init__(self):
        self.sessions_dir = Path("interview_sessions")
        self.sessions_dir.mkdir(exist_ok=True)
        self.openai_client = initialize_openai_client()
        
        # Default questions if JSON file not found
        self.default_questions = {
            "categories": [
                {
                    "name": "General Interview Questions",
                    "description": "Common questions asked in most interviews",
                    "questions": [
                        {
                            "id": "gen_001",
                            "question": "Tell me about yourself.",
                            "difficulty": "Easy",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_002", 
                            "question": "What are your greatest strengths?",
                            "difficulty": "Easy",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_003",
                            "question": "What is your biggest weakness?",
                            "difficulty": "Medium",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_004",
                            "question": "Why do you want to work here?",
                            "difficulty": "Medium",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_005",
                            "question": "Where do you see yourself in 5 years?",
                            "difficulty": "Medium",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_006",
                            "question": "Why are you leaving your current job?",
                            "difficulty": "Medium",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_007",
                            "question": "Describe a challenging situation you faced at work and how you handled it.",
                            "difficulty": "Hard",
                            "type": "behavioral"
                        },
                        {
                            "id": "gen_008",
                            "question": "Tell me about a time you failed and how you handled it.",
                            "difficulty": "Hard",
                            "type": "behavioral"
                        }
                    ]
                },
                {
                    "name": "Technical Questions",
                    "description": "Role-specific technical questions",
                    "questions": [
                        {
                            "id": "tech_001",
                            "question": "Explain your experience with [specific technology/tool].",
                            "difficulty": "Medium",
                            "type": "technical"
                        },
                        {
                            "id": "tech_002",
                            "question": "How would you approach solving [specific technical problem]?",
                            "difficulty": "Hard",
                            "type": "technical"
                        }
                    ]
                }
            ]
        }
    
    def load_questions(self) -> Dict:
        """Load questions from JSON file or use defaults"""
        try:
            with open("interview_questions.json", 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self.default_questions
        except json.JSONDecodeError:
            st.warning("Error parsing questions file, using defaults")
            return self.default_questions
    
    def get_categories(self) -> List[Dict]:
        """Get all question categories"""
        data = self.load_questions()
        return data.get("categories", [])
    
    def get_questions_by_category(self, category_name: str) -> List[Dict]:
        """Get questions for a specific category"""
        categories = self.get_categories()
        for category in categories:
            if category["name"] == category_name:
                return category.get("questions", [])
        return []
    
    def create_session(self, user_name: str, category: str, num_questions: int = 5) -> str:
        """Create a new interview practice session"""
        session_id = str(uuid.uuid4())
        questions = self.get_questions_by_category(category)
        
        if questions:
            selected_questions = random.sample(questions, min(num_questions, len(questions)))
        else:
            selected_questions = []
        
        session_data = {
            "session_id": session_id,
            "user_name": user_name,
            "category": category,
            "num_questions": num_questions,
            "start_time": datetime.datetime.now().isoformat(),
            "questions": selected_questions,
            "answers": [],
            "feedback": [],
            "completed": False,
            "current_question_index": 0
        }
        
        self.save_session(session_data)
        return session_id
    
    def load_session(self, session_id: str) -> Dict:
        """Load an existing session"""
        session_file = self.sessions_dir / f"{session_id}.json"
        try:
            with open(session_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return None
    
    def save_session(self, session_data: Dict):
        """Save session data"""
        session_id = session_data["session_id"]
        session_file = self.sessions_dir / f"{session_id}.json"
        
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
    
    def submit_answer(self, session_id: str, answer: str) -> bool:
        """Submit answer for current question"""
        session = self.load_session(session_id)
        if not session:
            return False
        
        current_q_idx = session["current_question_index"]
        if current_q_idx >= len(session["questions"]):
            return False
        
        # Save answer
        while len(session["answers"]) <= current_q_idx:
            session["answers"].append("")
        session["answers"][current_q_idx] = answer
        
        # Generate AI feedback
        current_question = session["questions"][current_q_idx]
        feedback = self.generate_ai_feedback(current_question, answer)
        
        # Save feedback
        while len(session["feedback"]) <= current_q_idx:
            session["feedback"].append({})
        session["feedback"][current_q_idx] = feedback
        
        # Move to next question
        session["current_question_index"] += 1
        if session["current_question_index"] >= len(session["questions"]):
            session["completed"] = True
            session["end_time"] = datetime.datetime.now().isoformat()
        
        self.save_session(session)
        return True
    
    def generate_ai_feedback(self, question: Dict, answer: str) -> Dict:
        """Generate AI feedback for an answer"""
        if not self.openai_client:
            return {"error": "OpenAI client not available"}
        
        if not answer.strip():
            return {"error": "Empty answer provided"}
        
        prompt = f"""
        Evaluate this interview answer using these criteria:

        QUESTION: {question['question']}
        ANSWER: {answer}

        Provide feedback in this exact format:

        1. Overall Score: [1-5]

        2. Strengths:
        - [List specific strengths]

        3. Areas for Improvement:
        - [List specific areas to improve]

        4. STAR Structure Analysis:
        - **Situation**: [Analysis]
        - **Task**: [Analysis] 
        - **Action**: [Analysis]
        - **Result**: [Analysis]

        5. Key Missing Elements:
        - [List what's missing]

        6. Suggestions for Better Response:
        - [Provide actionable suggestions]

        Score the answer 1-5 where:
        1 = Poor (vague, no examples, major issues)
        2 = Below Average (some issues, lacks depth)
        3 = Average (adequate but could be stronger)
        4 = Good (well-structured, good examples)
        5 = Excellent (compelling, detailed, perfect STAR)
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.3
            )
            
            feedback_text = response.choices[0].message.content.strip()
            
            # Extract score from feedback
            score_match = re.search(r'Overall Score:\s*(\d+)', feedback_text)
            score = int(score_match.group(1)) if score_match else 3
            
            return {
                "raw_feedback": feedback_text,
                "timestamp": datetime.datetime.now().isoformat(),
                "model_used": "gpt-4",
                "question_id": question.get("id", "unknown"),
                "question_text": question["question"],
                "generation_id": str(uuid.uuid4()),
                "score": score,
                "session_id": ""  # Will be set by caller
            }
            
        except Exception as e:
            return {"error": f"Failed to generate feedback: {str(e)}"}

# =====================================================
# WEB SCRAPING
# =====================================================

def convert_linkedin_url(url: str) -> str:
    """Convert LinkedIn collection URLs to direct job view URLs"""
    if "linkedin.com" in url and "/collections/" in url:
        # Extract job ID from collections URL
        job_id_match = re.search(r'/jobs/view/(\d+)', url)
        if job_id_match:
            job_id = job_id_match.group(1)
            return f"https://www.linkedin.com/jobs/view/{job_id}/"
    return url

def fetch_job_content(url: str) -> dict:
    """Fetch job content from URL"""
    try:
        # Convert URL if needed
        converted_url = convert_linkedin_url(url)
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(converted_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Simple text extraction
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        text = '\n'.join(line for line in lines if line)
        
        # Validate content
        validation = validate_job_content(text)
        
        return {
            "success": True,
            "content": text,
            "url": converted_url,
            "validation": validation
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# =====================================================
# STREAMLIT UI
# =====================================================

def render_resume_tailoring_tab():
    """Render the resume tailoring interface"""
    st.header("🎯 Resume Tailoring")
    
    # Check OpenAI availability
    api_key = get_openai_api_key()
    if not api_key:
        st.error("⚠️ OpenAI API key not found. Please add OPENAI_API_KEY to your .env file.")
        st.code("OPENAI_API_KEY=your_api_key_here")
        return
    
    # File upload
    st.subheader("📁 Upload Your Resume")
    uploaded_file = st.file_uploader(
        "Choose your resume file", 
        type=['pdf', 'docx', 'txt'],
        help="Supported formats: PDF, DOCX, TXT"
    )
    
    resume_text = None
    if uploaded_file:
        with st.spinner("📖 Extracting text from resume..."):
            resume_text = extract_text_from_file(uploaded_file)
        
        if resume_text:
            st.success("✅ Resume text extracted successfully!")
            with st.expander("📄 Preview extracted text"):
                st.text_area("Extracted Resume Content", resume_text, height=200, disabled=True)
        else:
            st.error("❌ Failed to extract text from resume")
            return
    
    # Job input methods
    st.subheader("💼 Job Information")
    
    input_method = st.radio(
        "How would you like to provide job information?",
        ["📝 Paste job description", "🔗 Enter job URL"]
    )
    
    job_description = None
    
    if input_method == "📝 Paste job description":
        job_description = st.text_area(
            "Paste the job description here:",
            height=200,
            placeholder="Paste the complete job posting text here..."
        )
        
        if job_description:
            validation = validate_job_content(job_description)
            if validation["valid"]:
                st.success(f"✅ Good job content (Score: {validation['score']:.1f})")
            else:
                st.warning(f"⚠️ {validation['reason']} (Score: {validation['score']:.1f})")
    
    elif input_method == "🔗 Enter job URL":
        job_url = st.text_input(
            "Enter job posting URL:",
            placeholder="https://linkedin.com/jobs/view/123456789"
        )
        
        if job_url and st.button("🔍 Fetch Job Content"):
            with st.spinner("🌐 Fetching job content..."):
                result = fetch_job_content(job_url)
            
            if result["success"]:
                job_description = result["content"]
                validation = result["validation"]
                
                if validation["valid"]:
                    st.success(f"✅ Job content fetched successfully! (Score: {validation['score']:.1f})")
                else:
                    st.warning(f"⚠️ {validation['reason']} (Score: {validation['score']:.1f})")
                
                with st.expander("📄 Preview fetched content"):
                    st.text_area("Fetched Job Content", job_description, height=200, disabled=True)
            else:
                st.error(f"❌ Failed to fetch job content: {result['error']}")
    
    # Tailoring options
    if resume_text and job_description:
        st.subheader("⚙️ Tailoring Options")
        
        aggressiveness = st.slider(
            "Tailoring Aggressiveness",
            min_value=1,
            max_value=10,
            value=8,
            help="Higher values mean more aggressive keyword optimization"
        )
        
        if st.button("🚀 Tailor Resume", type="primary"):
            with st.spinner("🤖 AI is tailoring your resume..."):
                result = tailor_resume_with_openai(resume_text, job_description, aggressiveness)
            
            if result["success"]:
                st.success("✅ Resume tailored successfully!")
                
                # Display tailored resume
                st.subheader("📄 Tailored Resume")
                tailored_resume = result["tailored_resume"]
                st.text_area("Tailored Resume Content", tailored_resume, height=400)
                
                # Download option
                st.download_button(
                    label="📥 Download Tailored Resume",
                    data=tailored_resume,
                    file_name=f"tailored_resume_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
                
                # Show analysis
                job_analysis = result["job_analysis"]
                validation = job_analysis["validation"]
                
                with st.expander("📊 Analysis Details"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Content Quality:**")
                        st.write(f"- Score: {validation['score']:.1f}")
                        st.write(f"- Job Indicators: {validation['job_indicators']}")
                        st.write(f"- Content Length: {validation['length']} chars")
                    
                    with col2:
                        st.write("**Extracted Keywords:**")
                        if job_analysis["tech_keywords"]:
                            st.write("Technical:", ", ".join(job_analysis["tech_keywords"]))
                        if job_analysis["action_verbs"]:
                            st.write("Action Verbs:", ", ".join(job_analysis["action_verbs"][:5]))
            else:
                st.error(f"❌ Tailoring failed: {result['error']}")

def render_interview_practice_tab():
    """Render the interview practice interface"""
    st.header("🎯 Interview Practice")
    
    # Initialize session manager
    if 'interview_manager' not in st.session_state:
        st.session_state.interview_manager = InterviewPracticeManager()
    
    manager = st.session_state.interview_manager
    
    # Check OpenAI availability
    if not manager.openai_client:
        st.error("⚠️ OpenAI API key not found. Please add OPENAI_API_KEY to your .env file.")
        st.code("OPENAI_API_KEY=your_api_key_here")
        return
    
    # Session management
    if 'current_session_id' not in st.session_state:
        st.session_state.current_session_id = None
    
    # Load current session or start new one
    current_session = None
    if st.session_state.current_session_id:
        current_session = manager.load_session(st.session_state.current_session_id)
    
    # New session setup
    if not current_session:
        st.subheader("🚀 Start New Interview Practice")
        
        col1, col2 = st.columns(2)
        
        with col1:
            user_name = st.text_input("Your Name:", value="Anonymous")
        
        with col2:
            categories = manager.get_categories()
            category_names = [cat["name"] for cat in categories]
            selected_category = st.selectbox("Question Category:", category_names)
        
        num_questions = st.slider("Number of Questions:", 1, 10, 5)
        
        if st.button("🎯 Start Practice Session", type="primary"):
            session_id = manager.create_session(user_name, selected_category, num_questions)
            st.session_state.current_session_id = session_id
            st.rerun()
    
    else:
        # Active session interface
        st.subheader(f"📋 Interview Session: {current_session['category']}")
        
        # Progress bar
        progress = current_session["current_question_index"] / len(current_session["questions"])
        st.progress(progress)
        st.write(f"Question {current_session['current_question_index'] + 1} of {len(current_session['questions'])}")
        
        if not current_session["completed"]:
            # Current question
            current_q_idx = current_session["current_question_index"]
            current_question = current_session["questions"][current_q_idx]
            
            st.write("### 🤔 Current Question:")
            st.info(current_question["question"])
            
            # Answer input
            answer_key = f"answer_{current_q_idx}"
            if answer_key not in st.session_state:
                st.session_state[answer_key] = ""
            
            answer = st.text_area(
                "Your Answer:",
                value=st.session_state[answer_key],
                height=150,
                placeholder="Type your answer here using the STAR method (Situation, Task, Action, Result)..."
            )
            st.session_state[answer_key] = answer
            
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                if st.button("⏭️ Skip Question"):
                    manager.submit_answer(st.session_state.current_session_id, "")
                    st.rerun()
            
            with col2:
                if st.button("📝 Submit Answer", type="primary", disabled=not answer.strip()):
                    with st.spinner("🤖 Generating AI feedback..."):
                        success = manager.submit_answer(st.session_state.current_session_id, answer)
                    
                    if success:
                        st.success("✅ Answer submitted!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Failed to submit answer")
        
        # Show feedback for previous questions
        if current_session["feedback"]:
            st.subheader("📊 Your Feedback")
            
            for i, feedback in enumerate(current_session["feedback"]):
                if feedback and "raw_feedback" in feedback:
                    question = current_session["questions"][i]
                    answer = current_session["answers"][i] if i < len(current_session["answers"]) else ""
                    
                    with st.expander(f"Question {i+1}: {question['question'][:50]}..."):
                        st.write("**Your Answer:**")
                        st.write(answer if answer else "_Skipped_")
                        
                        st.write("**AI Feedback:**")
                        st.write(f"**Score: {feedback.get('score', 'N/A')}/5**")
                        st.write(feedback["raw_feedback"])
        
        # Session complete
        if current_session["completed"]:
            st.success("🎉 Interview practice session completed!")
            
            # Calculate average score
            scores = [f.get("score", 0) for f in current_session["feedback"] if f and "score" in f]
            avg_score = sum(scores) / len(scores) if scores else 0
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Score", f"{avg_score:.1f}/5")
            with col2:
                st.metric("Questions Answered", len([a for a in current_session["answers"] if a]))
            with col3:
                st.metric("Total Questions", len(current_session["questions"]))
            
            if st.button("🔄 Start New Session"):
                st.session_state.current_session_id = None
                st.rerun()

def main():
    """Main application"""
    st.set_page_config(
        page_title="Resume Tailor Pro",
        page_icon="🎯",
        layout="wide"
    )
    
    # Header
    st.title("🎯 Resume Tailor Pro")
    st.markdown("*AI-powered resume tailoring and interview practice*")
    
    # Create tabs
    tab1, tab2 = st.tabs(["📄 Resume Tailoring", "🎯 Interview Practice"])
    
    with tab1:
        render_resume_tailoring_tab()
    
    with tab2:
        render_interview_practice_tab()
    
    # Sidebar info
    with st.sidebar:
        st.header("ℹ️ About")
        st.write("""
        **Resume Tailor Pro** helps you:
        - Tailor resumes to job postings
        - Practice interview questions
        - Get AI-powered feedback
        """)
        
        st.header("🔧 Setup")
        api_key = get_openai_api_key()
        if api_key:
            st.success("✅ OpenAI API configured")
        else:
            st.error("❌ OpenAI API key required")
        
        st.header("📊 Stats")
        # Show session stats
        sessions_dir = Path("interview_sessions")
        if sessions_dir.exists():
            session_files = list(sessions_dir.glob("*.json"))
            st.metric("Total Sessions", len(session_files))

if __name__ == "__main__":
    main()