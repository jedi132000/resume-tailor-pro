#!/usr/bin/env python3
"""
Resume Tailor Pro - Complete Application
A comprehensive resume tailoring and interview practice application with speech-to-text support

Optional Dependencies for Speech Features:
- pip install SpeechRecognition
- pip install pyaudio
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
import shutil
try:
    from streamlit_webrtc import webrtc_streamer, AudioProcessorBase, WebRtcMode
    WEBRTC_AVAILABLE = True
except ImportError:
    WEBRTC_AVAILABLE = False

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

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

def extract_name_from_resume(resume_content: str) -> str:
    """Extract candidate's name from resume content using various methods"""
    if not resume_content:
        return ""
    
    # Method 1: Common name patterns at the beginning of resume
    lines = resume_content.strip().split('\n')
    first_lines = [line.strip() for line in lines[:10] if line.strip()]
    
    # Look for name patterns in first few lines
    for line in first_lines:
        # Skip common resume headers
        skip_words = ['resume', 'curriculum vitae', 'cv', 'contact', 'phone', 'email', 'address', 'objective', 'summary']
        if any(word in line.lower() for word in skip_words):
            continue
            
        # Look for patterns that suggest a name
        # Names are typically 2-4 words, mostly alphabetic, at start of line
        words = line.split()
        if 2 <= len(words) <= 4:
            # Check if it looks like a name (mostly letters, proper case)
            if all(word.replace('-', '').replace("'", '').isalpha() for word in words):
                if any(word[0].isupper() for word in words):  # At least one capitalized word
                    # Filter out common non-name phrases
                    non_names = ['the', 'and', 'or', 'with', 'for', 'experience', 'professional', 'senior', 'junior']
                    if not any(word.lower() in non_names for word in words):
                        return ' '.join(words)
    
    # Method 2: Look for "Name:" or similar patterns
    name_patterns = [
        r'name:\s*([A-Z][a-z]+ [A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'^([A-Z][a-z]+ [A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*$',
    ]
    
    for pattern in name_patterns:
        for line in first_lines[:5]:
            match = re.search(pattern, line, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
    
    # Method 3: Use AI to extract name if available
    try:
        client = initialize_openai_client()
        if client and len(resume_content) > 100:
            prompt = f"""
            Extract the candidate's full name from this resume. Return ONLY the name, nothing else.
            If you cannot find a clear name, return "Unknown".
            
            Resume excerpt:
            {resume_content[:500]}
            """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0
            )
            
            extracted_name = response.choices[0].message.content.strip()
            if extracted_name and extracted_name.lower() != "unknown":
                # Validate it looks like a name
                words = extracted_name.split()
                if 2 <= len(words) <= 4 and all(word.replace('-', '').isalpha() for word in words):
                    return extracted_name
    except Exception:
        pass  # Fall back to empty string if AI extraction fails
    
    return ""  # Return empty if no name found

# =====================================================
# SPEECH-TO-TEXT COMPONENTS
# =====================================================

def render_speech_to_text_interface(question_text: str) -> str:
    """Render speech-to-text interface for interview answers"""
    
    # Check if speech recognition is available
    if not SPEECH_RECOGNITION_AVAILABLE:
        st.warning("⚠️ Speech recognition not available. Install: pip install SpeechRecognition pyaudio")
        return ""
    
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 15px; border-radius: 10px; margin: 10px 0; text-align: center;">
        <h4 style="color: white; margin: 0;">🎤 Practice Speaking Your Answer</h4>
        <p style="color: #f0f0f0; margin: 5px 0 0 0; font-size: 14px;">Click record, speak naturally, then review and edit your transcript</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Speech input options
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Simple speech recognition button
        if st.button("🎤 Start Recording", type="primary", help="Click to start voice recording"):
            with st.spinner("🎤 Listening... Speak now!"):
                try:
                    transcript = capture_speech()
                    if transcript:
                        st.session_state[f'speech_transcript'] = transcript
                        st.success(f"✅ Speech captured: '{transcript[:50]}...'") 
                    else:
                        st.error("❌ No speech detected. Please try again.")
                except Exception as e:
                    st.error(f"❌ Speech recognition error: {str(e)}")
    
    with col2:
        # Recording tips
        with st.expander("📊 Tips for Best Results"):
            st.write("""
            • **Speak clearly** and at normal pace
            • **Minimize background noise**
            • **Use STAR method** (Situation, Task, Action, Result)
            • **Practice 1-2 minutes** per answer
            • **Review transcript** before submitting
            """)
    
    # Display and edit transcript
    transcript = st.session_state.get('speech_transcript', '')
    
    if transcript:
        st.markdown("""
        <div style="background-color: #e8f5e8; padding: 10px; border-radius: 5px; border-left: 3px solid #28a745; margin: 10px 0;">
            <p style="margin: 0; color: #155724; font-weight: bold;">✨ Your Speech Transcript:</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Editable transcript with analysis
        col1, col2 = st.columns([3, 1])
        
        with col1:
            edited_transcript = st.text_area(
                "Review and edit your transcript:",
                value=transcript,
                height=120,
                help="Edit any errors from speech recognition",
                key="transcript_editor"
            )
        
        with col2:
            # Quick transcript analysis
            word_count = len(edited_transcript.split())
            char_count = len(edited_transcript)
            
            st.metric("Word Count", word_count)
            st.metric("Characters", char_count)
            
            # Speaking time estimate
            est_time = word_count / 150  # Average 150 WPM
            st.metric("Est. Speaking Time", f"{est_time:.1f}min")
            
            # Quality indicators
            if word_count > 50:
                st.success("✅ Good length")
            elif word_count > 20:
                st.warning("⚠️ Could be longer")
            else:
                st.error("❌ Too short")
        
        # Audio playback simulation (placeholder)
        st.markdown("""
        <div style="background-color: #f8f9fa; padding: 10px; border-radius: 5px; margin: 10px 0;">
            <p style="margin: 0;"><strong>🔊 Audio Playback:</strong> <em>Feature coming soon - you'll be able to hear your recorded answer</em></p>
        </div>
        """, unsafe_allow_html=True)
        
        return edited_transcript
    
    return ""

def capture_speech(duration: int = 10) -> str:
    """Capture speech using microphone and convert to text"""
    if not SPEECH_RECOGNITION_AVAILABLE:
        return ""
    
    try:
        r = sr.Recognizer()
        
        # Use microphone as source
        with sr.Microphone() as source:
            # Adjust for ambient noise
            r.adjust_for_ambient_noise(source, duration=1)
            
            # Listen for speech with timeout
            audio = r.listen(source, timeout=duration, phrase_time_limit=duration)
        
        # Convert to text using Google Speech Recognition
        try:
            transcript = r.recognize_google(audio)
            return transcript
        except sr.UnknownValueError:
            return ""  # No speech detected
        except sr.RequestError:
            # Fallback to offline recognition if available
            try:
                transcript = r.recognize_sphinx(audio)
                return transcript
            except:
                return ""
    
    except Exception as e:
        st.error(f"Microphone error: {str(e)}")
        return ""

def analyze_speech_quality(transcript: str) -> Dict:
    """Analyze the quality and characteristics of spoken response"""
    if not transcript:
        return {}
    
    words = transcript.split()
    sentences = transcript.split('.')
    
    # Basic metrics
    word_count = len(words)
    sentence_count = len([s for s in sentences if s.strip()])
    avg_words_per_sentence = word_count / max(sentence_count, 1)
    
    # STAR method detection
    star_indicators = {
        'situation': ['situation', 'context', 'when', 'where', 'background'],
        'task': ['task', 'responsibility', 'objective', 'goal', 'needed'],
        'action': ['action', 'did', 'implemented', 'created', 'managed', 'led'],
        'result': ['result', 'outcome', 'achieved', 'improved', 'increased', 'success']
    }
    
    star_score = {}
    transcript_lower = transcript.lower()
    
    for component, indicators in star_indicators.items():
        score = sum(1 for indicator in indicators if indicator in transcript_lower)
        star_score[component] = min(score, 3)  # Max 3 points per component
    
    # Professional language indicators
    professional_words = ['developed', 'managed', 'led', 'implemented', 'achieved', 
                         'collaborated', 'analyzed', 'optimized', 'strategic', 'innovative']
    professional_score = sum(1 for word in professional_words if word in transcript_lower)
    
    # Filler word detection
    filler_words = ['um', 'uh', 'like', 'you know', 'actually', 'basically']
    filler_count = sum(transcript_lower.count(filler) for filler in filler_words)
    
    return {
        'word_count': word_count,
        'sentence_count': sentence_count,
        'avg_words_per_sentence': avg_words_per_sentence,
        'star_score': star_score,
        'professional_score': professional_score,
        'filler_count': filler_count,
        'speaking_time_estimate': word_count / 150  # 150 WPM average
    }

def generate_personalized_interview_questions(resume_content: str, job_description: str, num_questions: int = 5) -> List[Dict]:
    """Generate personalized interview questions based on resume and job description"""
    client = initialize_openai_client()
    if not client:
        return []
    
    prompt = f"""
    You are an expert HR interviewer. Based on the candidate's resume and the job description, create {num_questions} highly personalized, realistic interview questions that an actual hiring manager would ask for this specific role.
    
    RESUME:
    {resume_content}
    
    JOB DESCRIPTION:
    {job_description}
    
    Create questions that:
    1. Reference specific experiences from their resume
    2. Test skills mentioned in the job requirements
    3. Explore gaps or concerns a hiring manager might have
    4. Are realistic for the seniority level and role
    5. Mix behavioral, technical, and situational questions
    
    Return ONLY a JSON array of question objects in this exact format:
    [
        {{
            "id": "personalized_001",
            "question": "Your specific question here",
            "difficulty": "Easy|Medium|Hard",
            "type": "behavioral|technical|situational",
            "reasoning": "Why this question is relevant based on resume/job"
        }}
    ]
    
    Make questions specific and personal - reference actual companies, roles, or technologies from their background.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7
        )
        
        # Parse the JSON response
        questions_text = response.choices[0].message.content.strip()
        
        # Clean up the response to ensure it's valid JSON
        if questions_text.startswith('```json'):
            questions_text = questions_text.replace('```json', '').replace('```', '')
        
        questions = json.loads(questions_text)
        
        # Validate and clean the questions
        validated_questions = []
        for i, q in enumerate(questions[:num_questions]):
            if isinstance(q, dict) and 'question' in q:
                validated_q = {
                    "id": q.get("id", f"personalized_{i+1:03d}"),
                    "question": q["question"],
                    "difficulty": q.get("difficulty", "Medium"),
                    "type": q.get("type", "behavioral"),
                    "reasoning": q.get("reasoning", "Personalized question based on your background")
                }
                validated_questions.append(validated_q)
        
        return validated_questions
        
    except Exception as e:
        st.error(f"Failed to generate personalized questions: {e}")
        return []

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
    
    def create_session(self, user_name: str, category: str, num_questions: int = 5, resume_content: str = None, job_description: str = None) -> str:
        """Create a new interview practice session"""
        session_id = str(uuid.uuid4())
        
        # Check if this is a personalized session
        if resume_content and job_description and category == "Personalized Interview":
            selected_questions = generate_personalized_interview_questions(resume_content, job_description, num_questions)
            if not selected_questions:
                # Fallback to default questions if personalization fails
                questions = self.get_questions_by_category("General Interview Questions")
                selected_questions = random.sample(questions, min(num_questions, len(questions))) if questions else []
        else:
            # Use traditional category-based questions
            questions = self.get_questions_by_category(category)
            selected_questions = random.sample(questions, min(num_questions, len(questions))) if questions else []
        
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
            "current_question_index": 0,
            "personalized": resume_content is not None and job_description is not None,
            "resume_content": resume_content,
            "job_description": job_description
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
        
        # Generate AI feedback with session context
        current_question = session["questions"][current_q_idx]
        feedback = self.generate_ai_feedback(current_question, answer, session)
        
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
    
    def generate_ai_feedback(self, question: Dict, answer: str, session_data: Dict = None) -> Dict:
        """Generate AI feedback for an answer with personalized context"""
        if not self.openai_client:
            return {"error": "OpenAI client not available"}
        
        if not answer.strip():
            return {"error": "Empty answer provided"}
        
        # Build context-aware prompt with candidate name
        candidate_name = session_data.get('user_name', 'the candidate') if session_data else 'the candidate'
        context_info = ""
        
        if session_data and session_data.get("personalized"):
            context_info = f"""
            
            CANDIDATE: {candidate_name}
            
            CANDIDATE'S BACKGROUND:
            {session_data.get('resume_content', '')[:1000]}...
            
            TARGET ROLE:
            {session_data.get('job_description', '')[:1000]}...
            
            QUESTION REASONING: {question.get('reasoning', 'Standard interview question')}
            
            Consider this context when evaluating {candidate_name}'s answer for relevance and role alignment.
            """
        
        prompt = f"""
        You are an expert hiring manager evaluating {candidate_name}'s interview response. {context_info}

        QUESTION: {question['question']}
        ANSWER: {answer}

        Provide comprehensive feedback in this exact format:

        1. Overall Score: [1-5]

        2. Strengths:
        - [List specific strengths, reference their background if relevant]

        3. Areas for Improvement:
        - [List specific areas to improve]

        4. STAR Structure Analysis:
        - **Situation**: [Analysis of context provided]
        - **Task**: [Analysis of responsibilities mentioned] 
        - **Action**: [Analysis of specific actions taken]
        - **Result**: [Analysis of outcomes and impact]

        5. Role Alignment:
        - [How well does this answer demonstrate fit for the target role?]

        6. Missing Elements:
        - [What key information is missing?]

        7. Speaking Quality (if applicable):
        - [Analysis of verbal communication style, clarity, confidence]
        
        8. Suggestions for Better Response:
        - [Provide actionable, specific suggestions for improvement]
        - [Include speaking tips if this was a verbal response]

        Score the answer 1-5 where:
        1 = Poor (vague, no examples, major issues, unclear communication)
        2 = Below Average (some issues, lacks depth or relevance, hesitant delivery)
        3 = Average (adequate but could be stronger, clear but not compelling)
        4 = Good (well-structured, good examples, confident delivery, shows role fit)
        5 = Excellent (compelling, detailed, perfect STAR, confident and articulate)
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
    st.markdown("""
    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; margin-bottom: 30px;">
        <h2 style="color: white; margin: 0; text-align: center;">🎯 AI Resume Tailoring</h2>
        <p style="color: #f0f0f0; text-align: center; margin: 10px 0 0 0;">Transform your resume to match any job posting perfectly</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check OpenAI availability
    api_key = get_openai_api_key()
    if not api_key:
        st.error("⚠️ OpenAI API key not found. Please add OPENAI_API_KEY to your .env file.")
        st.code("OPENAI_API_KEY=your_api_key_here")
        return
    
    # Enhanced file upload section
    st.markdown("""
    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #007bff;">
        <h3 style="margin-top: 0; color: #007bff;">📁 Step 1: Upload Your Resume</h3>
        <p>Upload your current resume in PDF, DOCX, or TXT format for AI analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose your resume file", 
        type=['pdf', 'docx', 'txt'],
        help="Supported formats: PDF, DOCX, TXT. Max file size: 10MB"
    )
    
    resume_text = None
    if uploaded_file:
        with st.spinner("📖 Extracting text from resume..."):
            resume_text = extract_text_from_file(uploaded_file)
        
        if resume_text:
            # Extract candidate name from resume
            candidate_name = extract_name_from_resume(resume_text)
            if candidate_name:
                st.session_state['candidate_name'] = candidate_name
                st.success(f"✅ Resume extracted successfully! Welcome, {candidate_name}!")
            else:
                st.success("✅ Resume text extracted successfully!")
                st.session_state['candidate_name'] = ""
            
            with st.expander("📄 Preview extracted text"):
                st.text_area("Extracted Resume Content", resume_text, height=200, disabled=True)
                if candidate_name:
                    st.info(f"🆔 Detected name: **{candidate_name}**")
        else:
            st.error("❌ Failed to extract text from resume")
            return
    
    # Enhanced job input section
    st.markdown("""
    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #28a745; margin-top: 30px;">
        <h3 style="margin-top: 0; color: #28a745;">💼 Step 2: Add Job Information</h3>
        <p>Provide the job posting details so AI can tailor your resume to match requirements</p>
    </div>
    """, unsafe_allow_html=True)
    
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
    
    # Enhanced tailoring options
    if resume_text and job_description:
        st.markdown("""
        <div style="background-color: #fff3cd; padding: 20px; border-radius: 10px; border-left: 5px solid #ffc107; margin-top: 30px;">
            <h3 style="margin-top: 0; color: #856404;">⚙️ Step 3: Customize Tailoring</h3>
            <p>Configure how aggressively the AI should optimize your resume</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            aggressiveness = st.slider(
                "AI Tailoring Intensity",
                min_value=1,
                max_value=10,
                value=8,
                help="1=Subtle changes, 10=Maximum optimization for ATS and keywords"
            )
            
            # Explain what each level means
            if aggressiveness <= 3:
                st.info("🔹 **Conservative:** Subtle keyword integration, maintains original tone")
            elif aggressiveness <= 6:
                st.info("🟡 **Moderate:** Balanced optimization, good keyword density")
            else:
                st.info("🔴 **Aggressive:** Maximum ATS optimization, heavy keyword integration")
        
        with col2:
            st.metric("Selected Level", f"{aggressiveness}/10")
            st.write("**Benefits:**")
            st.write("✅ ATS-friendly")
            st.write("✅ Keyword optimized")
            st.write("✅ Role-specific")
        
        # Enhanced action button
        st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)
        
        if st.button("🚀 Transform My Resume with AI", type="primary", help="Click to start the AI tailoring process"):
            # Enhanced progress indicators
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text('📋 Analyzing job requirements...')
            progress_bar.progress(25)
            time.sleep(0.5)
            
            status_text.text('🔍 Extracting key skills and technologies...')
            progress_bar.progress(50)
            time.sleep(0.5)
            
            status_text.text('🤖 AI is optimizing your resume content...')
            progress_bar.progress(75)
            
            result = tailor_resume_with_openai(resume_text, job_description, aggressiveness)
            
            progress_bar.progress(100)
            status_text.text('✅ Resume tailoring complete!')
            time.sleep(0.5)
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
            if result["success"]:
                st.balloons()
                st.success("✅ Resume tailored successfully! Your resume is now optimized for this position.")
                
                tailored_resume = result["tailored_resume"]
                
                # Enhanced results display
                st.markdown("""
                <div style="background-color: #d4edda; padding: 20px; border-radius: 10px; border-left: 5px solid #28a745; margin: 20px 0;">
                    <h3 style="margin-top: 0; color: #155724;">🎆 Tailoring Complete!</h3>
                    <p>Your resume has been optimized using advanced AI analysis</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Tabbed results view
                tab1, tab2, tab3 = st.tabs(["📄 Tailored Resume", "📊 Analysis", "📥 Export Options"])
                
                with tab1:
                    st.text_area("Your Optimized Resume", tailored_resume, height=400, help="This is your AI-optimized resume tailored for the job")
                
                with tab2:
                    # Show detailed analysis
                    job_analysis = result["job_analysis"]
                    validation = job_analysis["validation"]
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Job Content Quality", f"{validation['score']:.1f}/100")
                    with col2:
                        st.metric("Keywords Found", len(job_analysis["tech_keywords"]))
                    with col3:
                        st.metric("Action Verbs", len(job_analysis["action_verbs"]))
                    
                    if job_analysis["tech_keywords"]:
                        st.write("**🔑 Key Technologies Identified:**")
                        st.write(", ".join(job_analysis["tech_keywords"]))
                    
                    if job_analysis["action_verbs"]:
                        st.write("**⚡ Action Verbs Used:**")
                        st.write(", ".join(job_analysis["action_verbs"][:10]))
                
                with tab3:
                    st.write("📥 **Download Your Tailored Resume**")
                    
                    # Multiple export formats
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # TXT Download
                        st.download_button(
                            label="📄 Download as TXT",
                            data=tailored_resume,
                            file_name=f"tailored_resume_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain",
                            help="Plain text format, compatible with all systems"
                        )
                    
                    with col2:
                        # Markdown Download
                        markdown_resume = f"# Tailored Resume\n\n{tailored_resume}\n\n---\n*Tailored on {datetime.datetime.now().strftime('%B %d, %Y')} using Resume Tailor Pro*"
                        st.download_button(
                            label="� Download as Markdown",
                            data=markdown_resume,
                            file_name=f"tailored_resume_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                            mime="text/markdown",
                            help="Markdown format, great for further editing"
                        )
                    
                    st.info("💡 **Pro Tip:** Copy the text to your preferred word processor for final formatting and styling.")
                    
                    # Store resume and job data for interview practice
                    st.session_state['tailored_resume'] = tailored_resume
                    st.session_state['original_resume'] = resume_text
                    st.session_state['job_description'] = job_description
                    
                    # Email option
                    if st.button("📧 Prepare for Email"):
                        email_subject = "Tailored Resume - " + datetime.datetime.now().strftime('%Y-%m-%d')
                        email_body = f"Please find my tailored resume below:\n\n{tailored_resume}"
                        
                        st.text_area("Email Body (copy this)", email_body, height=200)
                        st.caption("Copy the above text to send your resume via email")
                
                # Call-to-action for interview practice
                st.markdown("""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; margin: 20px 0; text-align: center;">
                    <h3 style="color: white; margin: 0;">🎯 Ready for Interview Practice?</h3>
                    <p style="color: #f0f0f0; margin: 10px 0;">Now that your resume is tailored, practice with AI-generated questions specific to this role!</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🚀 Start Personalized Interview", type="primary", help="Practice with questions tailored to your resume and this job"):
                        # Switch to interview tab and trigger personalized session
                        st.session_state['switch_to_interview'] = True
                        st.success("✅ Ready for personalized interview practice!")
                        st.balloons()
                        time.sleep(2)
                        st.rerun()
                
                with col2:
                    if st.button("📊 Continue with Standard Questions", help="Practice with general interview questions"):
                        st.session_state['switch_to_interview'] = True
                        st.rerun()
                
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
    
    # New session setup with enhanced personalization
    if not current_session:
        st.markdown("""
        <div style="background-color: #f0f8ff; padding: 20px; border-radius: 10px; margin-bottom: 20px;">
            <h3 style="color: #1f77b4; margin-top: 0;">🚀 Start Your Interview Practice Session</h3>
            <p>Personalized AI coaching to improve your interview performance</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Auto-populate name from resume if available
            default_name = st.session_state.get('candidate_name', '')
            placeholder_text = "Enter your name for personalized feedback"
            
            if default_name:
                placeholder_text = f"Auto-detected: {default_name}"
            
            user_name = st.text_input(
                "👤 Your Name:", 
                value=default_name,
                placeholder=placeholder_text,
                help="Your name will be used to personalize the AI feedback. Auto-populated from your resume if detected."
            )
            
            # Show detection status
            if default_name:
                st.success(f"✨ Name auto-detected from resume!")
            elif 'original_resume' in st.session_state:
                st.info("💡 Upload a resume to auto-detect your name")
        
        with col2:
            categories = manager.get_categories()
            category_names = [cat["name"] for cat in categories]
            
            # Check if we have resume/job data from previous tailoring
            has_resume_data = 'tailored_resume' in st.session_state and 'job_description' in st.session_state
            
            if has_resume_data:
                category_names.insert(0, "🎯 Personalized Interview (Recommended)")
            
            # Add descriptions for each category
            category_info = {
                "🎯 Personalized Interview (Recommended)": "AI-generated questions based on your tailored resume and target job - Most realistic interview practice!"
            }
            for cat in categories:
                category_info[cat["name"]] = cat.get("description", "Interview questions for this category")
            
            selected_category = st.selectbox(
                "📋 Question Category:", 
                category_names,
                help="Choose the type of interview questions you want to practice"
            )
            
            # Show category description
            if selected_category and selected_category in category_info:
                if selected_category.startswith("🎯"):
                    st.success(f"✨ {category_info[selected_category]}")
                else:
                    st.info(f"💡 {category_info[selected_category]}")
        
        # Enhanced question selection with better UX
        col3, col4 = st.columns(2)
        with col3:
            num_questions = st.slider(
                "🎯 Number of Questions:", 
                min_value=1, 
                max_value=10, 
                value=5,
                help="Choose how many questions you want to practice"
            )
        
        with col4:
            st.metric(
                "Questions Available", 
                len(manager.get_questions_by_category(selected_category)) if selected_category else 0,
                help="Total questions in selected category"
            )
        
        # Enhanced start button with personalization
        if st.button("🎯 Start Practice Session", type="primary"):
            # Handle personalized interviews
            if selected_category.startswith("🎯 Personalized"):
                if has_resume_data:
                    with st.spinner("🤖 AI is generating personalized questions based on your resume and target job..."):
                        resume_content = st.session_state.get('original_resume', '')
                        job_content = st.session_state.get('job_description', '')
                        session_id = manager.create_session(
                            user_name or "Candidate", 
                            "Personalized Interview", 
                            num_questions,
                            resume_content,
                            job_content
                        )
                    st.success("✅ Personalized interview questions generated!")
                else:
                    st.error("❌ No resume/job data found. Please tailor a resume first.")
                    return
            else:
                session_id = manager.create_session(user_name or "Anonymous", selected_category, num_questions)
            
            st.session_state.current_session_id = session_id
            time.sleep(1)  # Brief pause for user to see the success message
            st.rerun()
    
    else:
        # Active session interface with personalization indicator
        session_title = current_session['category']
        candidate_name = current_session.get('user_name', 'Candidate')
        
        if current_session.get('personalized', False):
            if candidate_name and candidate_name != 'Candidate' and candidate_name != 'Anonymous':
                st.subheader(f"🎯 {candidate_name}'s Personalized Interview")
            else:
                st.subheader(f"🎯 Personalized Interview Session")
            st.info("✨ These questions are specifically generated for your background and target role!")
        else:
            if candidate_name and candidate_name != 'Candidate' and candidate_name != 'Anonymous':
                st.subheader(f"📋 {candidate_name}'s {session_title} Practice")
            else:
                st.subheader(f"📋 Interview Session: {session_title}")
        
        # Progress bar
        progress = current_session["current_question_index"] / len(current_session["questions"])
        st.progress(progress)
        st.write(f"Question {current_session['current_question_index'] + 1} of {len(current_session['questions'])}")
        
        if not current_session["completed"]:
            # Current question with enhanced context
            current_q_idx = current_session["current_question_index"]
            current_question = current_session["questions"][current_q_idx]
            
            st.write("### 🤔 Current Question:")
            st.info(current_question["question"])
            
            # Show reasoning for personalized questions
            if current_session.get('personalized', False) and 'reasoning' in current_question:
                with st.expander("💭 Why this question?"):
                    st.write(f"**Question Context:** {current_question['reasoning']}")
                    st.caption("This question was specifically generated based on your resume and the target job requirements.")
            
            # Enhanced answer input with speech-to-text options
            st.write("### 📝 How would you like to answer?")
            
            # Input method selection
            input_method = st.radio(
                "Choose your input method:",
                ["✍️ Type your answer", "🎤 Speak your answer", "🔄 Both (speak then edit)"],
                key=f"input_method_{current_q_idx}",
                help="Choose how you want to provide your answer"
            )
            
            answer_key = f"answer_{current_q_idx}"
            if answer_key not in st.session_state:
                st.session_state[answer_key] = ""
            
            answer = ""
            
            if input_method == "✍️ Type your answer":
                # Traditional text input
                answer = st.text_area(
                    "Your Answer:",
                    value=st.session_state[answer_key],
                    height=150,
                    placeholder="Type your answer using the STAR method (Situation, Task, Action, Result)...",
                    key=f"text_input_{current_q_idx}"
                )
            
            elif input_method == "🎤 Speak your answer":
                # Speech-to-text input
                if SPEECH_RECOGNITION_AVAILABLE:
                    speech_answer = render_speech_to_text_interface(current_question["question"])
                    if speech_answer:
                        answer = speech_answer
                        st.session_state[answer_key] = answer
                    
                    # Show speech quality analysis
                    if answer:
                        quality_analysis = analyze_speech_quality(answer)
                        
                        with st.expander("📊 Speech Quality Analysis"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Words", quality_analysis.get('word_count', 0))
                                st.metric("Sentences", quality_analysis.get('sentence_count', 0))
                            
                            with col2:
                                filler_count = quality_analysis.get('filler_count', 0)
                                filler_color = "normal" if filler_count < 3 else "inverse"
                                st.metric("Filler Words", filler_count)
                                st.metric("Professional Terms", quality_analysis.get('professional_score', 0))
                            
                            with col3:
                                speaking_time = quality_analysis.get('speaking_time_estimate', 0)
                                st.metric("Est. Speaking Time", f"{speaking_time:.1f}min")
                                
                                # STAR completeness
                                star_total = sum(quality_analysis.get('star_score', {}).values())
                                st.metric("STAR Completeness", f"{star_total}/12")
                
                else:
                    st.error("🎤 Speech recognition not available. Please install required packages.")
                    st.code("pip install SpeechRecognition pyaudio")
            
            else:  # Both methods
                # Speech first, then edit
                if SPEECH_RECOGNITION_AVAILABLE:
                    speech_answer = render_speech_to_text_interface(current_question["question"])
                    initial_value = speech_answer if speech_answer else st.session_state[answer_key]
                else:
                    initial_value = st.session_state[answer_key]
                    st.warning("🎤 Speech recognition not available, using text input only.")
                
                # Editable text area with speech transcript
                answer = st.text_area(
                    "Review and edit your answer:",
                    value=initial_value,
                    height=150,
                    placeholder="Speak your answer first, then edit the transcript here...",
                    key=f"combined_input_{current_q_idx}"
                )
            
            # Store the answer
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
        
        # Enhanced feedback section with better analytics
        if current_session["feedback"]:
            st.markdown("""
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 10px; margin: 20px 0;">
                <h3 style="color: #28a745; margin-top: 0;">📊 Your Performance Analytics</h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Performance metrics
            scores = [f.get("score", 0) for f in current_session["feedback"] if f and "score" in f]
            if scores:
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Average Score", f"{sum(scores)/len(scores):.1f}/5")
                with col2:
                    st.metric("Best Score", f"{max(scores)}/5")
                with col3:
                    st.metric("Questions Answered", len([a for a in current_session["answers"] if a]))
                with col4:
                    improvement = "📈" if len(scores) > 1 and scores[-1] > scores[0] else "📊"
                    st.metric("Trend", improvement)
            
            # Individual question feedback
            for i, feedback in enumerate(current_session["feedback"]):
                if feedback and "raw_feedback" in feedback:
                    question = current_session["questions"][i]
                    answer = current_session["answers"][i] if i < len(current_session["answers"]) else ""
                    score = feedback.get('score', 0)
                    
                    # Color-coded score display
                    score_color = "#28a745" if score >= 4 else "#ffc107" if score >= 3 else "#dc3545"
                    
                    with st.expander(f"Question {i+1}: {question['question'][:50]}... | Score: {score}/5"):
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.write("**Your Answer:**")
                            if answer:
                                st.text_area(f"Answer {i+1}", answer, height=100, disabled=True, key=f"answer_display_{i}")
                            else:
                                st.write("_Skipped_")
                        
                        with col2:
                            st.markdown(f"""
                            <div style="background-color: {score_color}; color: white; padding: 10px; border-radius: 5px; text-align: center;">
                                <h4 style="margin: 0;">Score: {score}/5</h4>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            difficulty = question.get('difficulty', 'Medium')
                            st.write(f"**Difficulty:** {difficulty}")
                            st.write(f"**Type:** {question.get('type', 'Behavioral')}")
                        
                        st.write("**AI Feedback:**")
                        st.write(feedback["raw_feedback"])
        
        # Enhanced session completion with gamification
        if current_session["completed"]:
            # Calculate detailed analytics
            scores = [f.get("score", 0) for f in current_session["feedback"] if f and "score" in f]
            avg_score = sum(scores) / len(scores) if scores else 0
            answered_questions = len([a for a in current_session["answers"] if a])
            total_questions = len(current_session["questions"])
            completion_rate = (answered_questions / total_questions * 100) if total_questions > 0 else 0
            
            # Gamified completion message
            if avg_score >= 4.5:
                st.balloons()
                completion_message = "🏆 **Outstanding Performance!** You're interview-ready!"
                badge = "🥇 Gold"
                color = "#FFD700"
            elif avg_score >= 3.5:
                completion_message = "🎯 **Great Job!** Strong interview skills demonstrated."
                badge = "🥈 Silver"  
                color = "#C0C0C0"
            elif avg_score >= 2.5:
                completion_message = "📈 **Good Progress!** Keep practicing to improve."
                badge = "🥉 Bronze"
                color = "#CD7F32"
            else:
                completion_message = "💪 **Keep Practicing!** You're on the right path."
                badge = "🎯 Learner"
                color = "#808080"
            
            st.markdown(f"""
            <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 15px; text-align: center; margin: 20px 0;">
                <h2 style="color: white; margin: 0;">🎉 Session Complete!</h2>
                <p style="color: #f0f0f0; font-size: 18px; margin: 10px 0;">{completion_message}</p>
                <div style="background-color: {color}; color: white; padding: 10px; border-radius: 25px; display: inline-block; margin-top: 10px;">
                    <strong>{badge} Achievement Unlocked!</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Detailed performance metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Average Score", f"{avg_score:.1f}/5", f"{avg_score-3:.1f}" if avg_score >= 3 else None)
            with col2:
                st.metric("Completion Rate", f"{completion_rate:.0f}%")
            with col3:
                st.metric("Questions Answered", f"{answered_questions}/{total_questions}")
            with col4:
                category_bonus = "✨ +5%" if current_session["category"] == "Technical Questions" else ""
                st.metric("Category", current_session["category"], category_bonus)
            
            # Performance insights
            with st.expander("📊 Detailed Performance Analysis"):
                if scores:
                    # Score distribution
                    score_counts = {i: scores.count(i) for i in range(1, 6)}
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Score Distribution:**")
                        for score, count in score_counts.items():
                            if count > 0:
                                percentage = (count / len(scores)) * 100
                                st.write(f"⭐ {score}/5: {count} questions ({percentage:.0f}%)")
                    
                    with col2:
                        st.write("**Improvement Areas:**")
                        low_scores = [i for i, s in enumerate(scores) if s < 3]
                        if low_scores:
                            st.write("Focus on questions:", ", ".join([str(i+1) for i in low_scores[:3]]))
                        else:
                            st.write("🎉 Great performance across all questions!")
                
                # Personalized recommendations
                st.write("**📚 Personalized Recommendations:**")
                if avg_score < 3:
                    st.write("• Practice the STAR method (Situation, Task, Action, Result)")
                    st.write("• Prepare specific examples from your experience")
                    st.write("• Focus on quantifiable achievements")
                elif avg_score < 4:
                    st.write("• Work on providing more specific details")
                    st.write("• Include measurable outcomes in your answers")
                    st.write("• Practice storytelling techniques")
                else:
                    st.write("• Maintain your excellent performance")
                    st.write("• Try more challenging question categories")
                    st.write("• Focus on executive-level communication")
            
            # Action buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🔄 Practice Same Category", type="secondary"):
                    st.session_state.current_session_id = None
                    st.rerun()
            
            with col2:
                if st.button("🎯 Try New Category", type="primary"):
                    st.session_state.current_session_id = None
                    st.rerun()
            
            with col3:
                if st.button("📊 View All Sessions"):
                    st.info("📈 Check the sidebar for your complete progress analytics!")

def main():
    """Main application"""
    st.set_page_config(
        page_title="Resume Tailor Pro",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Enhanced Header with better visual design
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="color: #1f77b4; margin-bottom: 10px;">🎯 Resume Tailor Pro</h1>
        <p style="font-size: 18px; color: #666; margin-bottom: 30px;">
            AI-powered resume optimization and interview practice platform
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature overview with enhanced clarity
    with st.expander("ℹ️ How Resume Tailor Pro Works", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            ### 📄 Resume Tailoring Process
            1. **Upload** your resume (PDF, DOCX, TXT)
            2. **Add** job description (paste text or URL)
            3. **AI Analysis** extracts key requirements
            4. **Smart Tailoring** optimizes your content
            5. **Download** your optimized resume
            
            **AI provides:** Keyword optimization, ATS compatibility, role-specific customization
            """)
        
        with col2:
            st.markdown("""
            ### 🎯 Interview Practice System
            1. **Choose** from 6+ question categories
            2. **Answer** questions using STAR method
            3. **AI Feedback** with 1-5 scoring
            4. **Detailed Analysis** of strengths/weaknesses
            5. **Progress Tracking** across sessions
            
            **AI evaluates:** STAR structure, depth, specificity, professional communication
            """)
    
    # Handle tab switching
    if 'switch_to_interview' in st.session_state and st.session_state['switch_to_interview']:
        default_tab = 1  # Interview Practice tab
        st.session_state['switch_to_interview'] = False
    else:
        default_tab = 0  # Resume Tailoring tab
    
    # Create tabs
    tab1, tab2 = st.tabs(["📄 Resume Tailoring", "🎯 Interview Practice"])
    
    with tab1:
        render_resume_tailoring_tab()
    
    with tab2:
        render_interview_practice_tab()
        
        # Auto-display personalized interview option if coming from resume tailoring
        if ('tailored_resume' in st.session_state and 
            'current_session_id' not in st.session_state and 
            default_tab == 1):
            
            candidate_name = st.session_state.get('candidate_name', '')
            welcome_message = f"Welcome, {candidate_name}! " if candidate_name else ""
            
            st.markdown(f"""
            <div style="background-color: #e8f5e8; padding: 15px; border-radius: 10px; border-left: 4px solid #28a745; margin-bottom: 20px;">
                <h4 style="color: #155724; margin-top: 0;">🎯 Personalized Interview Ready!</h4>
                <p style="color: #155724; margin-bottom: 0;">{welcome_message}Your resume has been tailored. You can now practice with AI-generated questions specifically for this role.</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Enhanced sidebar with comprehensive analytics and guidance
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 10px; background-color: #e8f4fd; border-radius: 10px; margin-bottom: 20px;">
            <h3 style="color: #1f77b4; margin: 0;">🎯 Your AI Career Coach</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Setup Status with enhanced feedback
        st.header("🔧 System Status")
        
        # AI Status
        api_key = get_openai_api_key()
        if api_key:
            st.success("✅ OpenAI API Connected")
            st.caption("All AI features are available")
        else:
            st.error("❌ OpenAI API Required")
            st.caption("Add OPENAI_API_KEY to .env file")
            st.code("OPENAI_API_KEY=sk-...", language="bash")
        
        # Speech Recognition Status
        if SPEECH_RECOGNITION_AVAILABLE:
            st.success("✅ Speech Recognition Available")
            st.caption("Voice input enabled for interviews")
        else:
            st.warning("⚠️ Speech Recognition Not Available")
            st.caption("Install: pip install SpeechRecognition pyaudio")
            
            if st.button("💻 Install Speech Recognition"):
                st.code("""
                # Install required packages:
                pip install SpeechRecognition
                pip install pyaudio
                
                # On macOS, you might need:
                brew install portaudio
                pip install pyaudio
                
                # On Ubuntu/Debian:
                sudo apt install python3-pyaudio
                """, language="bash")
        
        st.divider()
        
        # Enhanced Analytics Dashboard
        st.header("📊 Your Progress")
        sessions_dir = Path("interview_sessions")
        
        if sessions_dir.exists():
            session_files = list(sessions_dir.glob("*.json"))
            total_sessions = len(session_files)
            
            # Calculate detailed analytics
            total_questions = 0
            total_scores = []
            completed_sessions = 0
            
            for session_file in session_files:
                try:
                    with open(session_file, 'r') as f:
                        session_data = json.load(f)
                    
                    if session_data.get('completed', False):
                        completed_sessions += 1
                    
                    total_questions += len(session_data.get('answers', []))
                    
                    for feedback in session_data.get('feedback', []):
                        if feedback and 'score' in feedback:
                            total_scores.append(feedback['score'])
                
                except Exception:
                    continue
            
            # Display metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Sessions", total_sessions)
                st.metric("Completed", completed_sessions)
            
            with col2:
                st.metric("Questions Answered", total_questions)
                if total_scores:
                    avg_score = sum(total_scores) / len(total_scores)
                    st.metric("Avg Score", f"{avg_score:.1f}/5")
                else:
                    st.metric("Avg Score", "No data")
            
            # Progress insights
            if total_scores:
                if avg_score >= 4:
                    st.success("🌟 Excellent performance!")
                elif avg_score >= 3:
                    st.info("📈 Good progress, keep improving!")
                else:
                    st.warning("💪 Practice more to improve!")
        
        else:
            st.metric("Total Sessions", 0)
            st.info("👋 Start your first session!")
        
        st.divider()
        
        # Quick Tips Section
        st.header("� Pro Tips")
        tips = [
            "Use STAR method: Situation, Task, Action, Result",
            "Be specific with examples and metrics",
            "Practice regularly to improve your scores", 
            "Tailor your resume for each job application",
            "Review AI feedback to identify patterns"
        ]
        
        selected_tip = random.choice(tips)
        st.info(f"💡 {selected_tip}")
        
        # Quick Actions
        st.header("⚡ Quick Actions")
        if st.button("🆕 Clear All Sessions", help="Remove all interview session data"):
            if sessions_dir.exists():
                import shutil
                shutil.rmtree(sessions_dir)
                sessions_dir.mkdir(exist_ok=True)
                st.success("All sessions cleared!")
                st.rerun()
        
        if st.button("📱 Export Progress", help="Download your session data"):
            # This would implement export functionality
            st.info("Export feature coming soon!")

if __name__ == "__main__":
    main()