import streamlit as st
import json
import time
import datetime
import uuid
import os
from pathlib import Path
import pandas as pd
from typing import Dict, List, Any
import openai
from utils import get_openai_api_key

class InterviewPracticeManager:
    """Manages interview practice sessions, questions, and user progress"""
    
    def __init__(self):
        self.questions_file = "interview_questions.json"
        self.sessions_dir = Path("interview_sessions")
        self.sessions_dir.mkdir(exist_ok=True)
        self.openai_client = None
        self._initialize_openai()
        
    def _initialize_openai(self):
        """Initialize OpenAI client"""
        try:
            api_key = get_openai_api_key()
            if api_key:
                openai.api_key = api_key
                self.openai_client = openai
        except Exception as e:
            st.error(f"Failed to initialize OpenAI: {e}")
    
    def load_questions(self) -> Dict:
        """Load questions from JSON file"""
        try:
            with open(self.questions_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            st.error(f"Questions file {self.questions_file} not found")
            return {"categories": [], "evaluation_criteria": {}}
        except json.JSONDecodeError as e:
            st.error(f"Error parsing questions file: {e}")
            return {"categories": [], "evaluation_criteria": {}}
    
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
        session_data = {
            "session_id": session_id,
            "user_name": user_name,
            "category": category,
            "num_questions": num_questions,
            "start_time": datetime.datetime.now().isoformat(),
            "questions": [],
            "answers": [],
            "feedback": [],
            "completed": False,
            "current_question_index": 0
        }
        
        # Select random questions from category
        questions = self.get_questions_by_category(category)
        if questions:
            import random
            selected_questions = random.sample(questions, min(num_questions, len(questions)))
            session_data["questions"] = selected_questions
        
        # Save session
        session_file = self.sessions_dir / f"{session_id}.json"
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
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
    
    def save_answer(self, session_id: str, question_index: int, answer: str, audio_file=None):
        """Save an answer to the session"""
        session_data = self.load_session(session_id)
        if not session_data:
            return False
        
        # Ensure answers list is long enough
        while len(session_data["answers"]) <= question_index:
            session_data["answers"].append(None)
        
        # Ensure feedback list is long enough
        while len(session_data["feedback"]) <= question_index:
            session_data["feedback"].append(None)
        
        # Save answer
        answer_data = {
            "text": answer,
            "timestamp": datetime.datetime.now().isoformat(),
            "session_id": session_id,  # Add session_id for verification
            "question_index": question_index,  # Add index for verification
            "audio_file": None  # Could be implemented for audio uploads
        }
        session_data["answers"][question_index] = answer_data
        
        # Save session immediately after answer
        self.save_session(session_data)
        return True
    
    def save_feedback(self, session_id: str, question_index: int, feedback_data: Dict):
        """Save feedback separately to prevent data mixing"""
        session_data = self.load_session(session_id)
        if not session_data:
            return False
        
        # Ensure feedback list is long enough
        while len(session_data["feedback"]) <= question_index:
            session_data["feedback"].append(None)
        
        # Add verification data to feedback
        feedback_data["session_id"] = session_id
        feedback_data["question_index"] = question_index
        
        session_data["feedback"][question_index] = feedback_data
        self.save_session(session_data)
        return True
    
    def generate_ai_feedback(self, question: Dict, answer: str) -> Dict:
        """Generate AI feedback for an answer using OpenAI"""
        if not self.openai_client:
            return {"error": "OpenAI not available"}
        
        try:
            prompt = f"""
            You are an expert interview coach. Please evaluate the following interview answer and provide detailed feedback.

            Question: {question['question']}
            Expected Focus Areas: {', '.join(question.get('focus_areas', []))}
            Ideal Structure: {question.get('ideal_structure', 'Clear and structured response')}
            
            Candidate's Answer: {answer}
            
            Please provide feedback in the following format:
            1. Overall Score (1-5, where 5 is excellent)
            2. Strengths (what the candidate did well)
            3. Areas for Improvement (specific suggestions)
            4. STAR Structure Analysis (if applicable - Situation, Task, Action, Result)
            5. Key Missing Elements (if any)
            6. Suggestions for Better Response
            
            Be constructive and specific in your feedback.
            """
            
            response = self.openai_client.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert interview coach providing detailed, constructive feedback."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            feedback_text = response.choices[0].message.content
            
            # Parse feedback for structure (simplified)
            feedback_data = {
                "raw_feedback": feedback_text,
                "timestamp": datetime.datetime.now().isoformat(),
                "model_used": "gpt-4",
                "question_id": question.get('id', 'unknown'),
                "question_text": question.get('question', ''),
                "generation_id": str(uuid.uuid4())  # Unique ID for this feedback
            }
            
            # Try to extract score from feedback
            import re
            score_match = re.search(r'Overall Score.*?(\d+)', feedback_text, re.IGNORECASE)
            if score_match:
                feedback_data["score"] = int(score_match.group(1))
            else:
                feedback_data["score"] = 3  # Default score
            
            return feedback_data
            
        except Exception as e:
            return {
                "error": f"Failed to generate feedback: {str(e)}",
                "timestamp": datetime.datetime.now().isoformat()
            }
    
    def get_user_sessions(self, user_name: str = None) -> List[Dict]:
        """Get all sessions for a user (or all sessions if no user specified)"""
        sessions = []
        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, 'r') as f:
                    session_data = json.load(f)
                    if user_name is None or session_data.get("user_name") == user_name:
                        sessions.append(session_data)
            except Exception:
                continue
        
        # Sort by start time (most recent first)
        sessions.sort(key=lambda x: x.get("start_time", ""), reverse=True)
        return sessions
    
    def calculate_session_stats(self, session_data: Dict) -> Dict:
        """Calculate statistics for a session"""
        stats = {
            "total_questions": len(session_data.get("questions", [])),
            "answered_questions": len([a for a in session_data.get("answers", []) if a is not None and a]),
            "average_score": 0,
            "completion_rate": 0,
            "time_spent": "N/A"
        }
        
        # Calculate completion rate
        if stats["total_questions"] > 0:
            stats["completion_rate"] = (stats["answered_questions"] / stats["total_questions"]) * 100
        
        # Calculate average score from feedback
        feedback_scores = []
        for feedback in session_data.get("feedback", []):
            if feedback is not None and isinstance(feedback, dict) and "score" in feedback:
                try:
                    score = float(feedback["score"])
                    if 1 <= score <= 5:  # Validate score range
                        feedback_scores.append(score)
                except (ValueError, TypeError):
                    continue
        
        if feedback_scores:
            stats["average_score"] = sum(feedback_scores) / len(feedback_scores)
        
        # Calculate time spent
        if session_data.get("start_time"):
            try:
                start_time = datetime.datetime.fromisoformat(session_data["start_time"])
                if session_data.get("completed"):
                    # Find the latest answer timestamp
                    latest_timestamp = start_time
                    for answer in session_data.get("answers", []):
                        if answer and isinstance(answer, dict) and answer.get("timestamp"):
                            answer_time = datetime.datetime.fromisoformat(answer["timestamp"])
                            if answer_time > latest_timestamp:
                                latest_timestamp = answer_time
                    
                    duration = latest_timestamp - start_time
                    stats["time_spent"] = str(duration).split(".")[0]  # Remove microseconds
                else:
                    # Session still in progress
                    duration = datetime.datetime.now() - start_time
                    stats["time_spent"] = str(duration).split(".")[0] + " (in progress)"
            except Exception:
                pass
        
        return stats
    
    def export_session_data(self, session_id: str, format: str = "json") -> str:
        """Export session data in various formats"""
        session_data = self.load_session(session_id)
        if not session_data:
            return None
        
        if format == "json":
            return json.dumps(session_data, indent=2)
        
        elif format == "csv":
            # Create a DataFrame for CSV export
            rows = []
            for i, question in enumerate(session_data.get("questions", [])):
                answers = session_data.get("answers", [])
                feedbacks = session_data.get("feedback", [])
                answer = answers[i] if i < len(answers) else None
                feedback = feedbacks[i] if i < len(feedbacks) else None
                
                row = {
                    "Question ID": question.get("id", f"q_{i}"),
                    "Question": question.get("question", ""),
                    "Category": session_data.get("category", ""),
                    "Answer": answer.get("text", "") if answer else "",
                    "Answer Timestamp": answer.get("timestamp", "") if answer else "",
                    "Feedback Score": feedback.get("score", "") if feedback else "",
                    "Feedback": feedback.get("raw_feedback", "") if feedback else ""
                }
                rows.append(row)
            
            df = pd.DataFrame(rows)
            return df.to_csv(index=False)
        
        elif format == "txt":
            # Create a text summary
            text_output = []
            text_output.append(f"Interview Practice Session Report")
            text_output.append(f"Session ID: {session_data['session_id']}")
            text_output.append(f"User: {session_data.get('user_name', 'Unknown')}")
            text_output.append(f"Category: {session_data.get('category', 'Unknown')}")
            text_output.append(f"Date: {session_data.get('start_time', 'Unknown')}")
            text_output.append("-" * 50)
            
            for i, question in enumerate(session_data.get("questions", [])):
                text_output.append(f"\nQuestion {i + 1}: {question.get('question', '')}")
                
                answers = session_data.get("answers", [])
                if i < len(answers) and answers[i]:
                    text_output.append(f"Answer: {answers[i].get('text', 'No answer provided')}")
                else:
                    text_output.append("Answer: No answer provided")
                
                feedbacks = session_data.get("feedback", [])
                if i < len(feedbacks) and feedbacks[i] and not feedbacks[i].get("error"):
                    text_output.append(f"Score: {feedbacks[i].get('score', 'N/A')}/5")
                    text_output.append(f"Feedback: {feedbacks[i].get('raw_feedback', 'No feedback available')}")
                else:
                    text_output.append("Feedback: Not available")
                
                text_output.append("-" * 30)
            
            return "\n".join(text_output)
        
        return None