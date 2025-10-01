#!/usr/bin/env python3
"""
Interview Practice Session Management Test Script
Tests the interview practice system to ensure no session mixing occurs
"""

import sys
import os
import json
import uuid
from datetime import datetime
from pathlib import Path

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from interview_manager import InterviewPracticeManager


def test_session_isolation():
    """Test that sessions are properly isolated"""
    print("🧪 Testing Session Isolation...")
    
    manager = InterviewPracticeManager()
    
    # Create two test sessions
    session1_id = manager.create_session("TestUser1", "Technical", 3)
    session2_id = manager.create_session("TestUser2", "Behavioral", 2)
    
    print(f"✅ Created Session 1: {session1_id[:8]}")
    print(f"✅ Created Session 2: {session2_id[:8]}")
    
    # Load both sessions
    session1_data = manager.load_session(session1_id)
    session2_data = manager.load_session(session2_id)
    
    # Verify sessions are different
    assert session1_data['session_id'] == session1_id, "Session 1 ID mismatch"
    assert session2_data['session_id'] == session2_id, "Session 2 ID mismatch"
    assert session1_data['user_name'] != session2_data['user_name'], "User names should be different"
    assert session1_data['category'] != session2_data['category'], "Categories should be different"
    
    print("✅ Sessions are properly isolated")
    
    # Test answer saving
    if session1_data.get('questions'):
        answer1 = "This is my answer for session 1, question 1"
        success1 = manager.save_answer(session1_id, 0, answer1)
        assert success1, "Failed to save answer for session 1"
        print("✅ Answer saved for Session 1")
    
    if session2_data.get('questions'):
        answer2 = "This is my answer for session 2, question 1"  
        success2 = manager.save_answer(session2_id, 0, answer2)
        assert success2, "Failed to save answer for session 2"
        print("✅ Answer saved for Session 2")
    
    # Reload sessions and verify answers are not mixed
    session1_reloaded = manager.load_session(session1_id)
    session2_reloaded = manager.load_session(session2_id)
    
    if session1_reloaded.get('answers') and session1_reloaded['answers'][0]:
        saved_answer1 = session1_reloaded['answers'][0]['text']
        assert saved_answer1 == answer1, f"Session 1 answer mismatch: expected '{answer1}', got '{saved_answer1}'"
        assert session1_reloaded['answers'][0]['session_id'] == session1_id, "Session 1 answer has wrong session_id"
        print("✅ Session 1 answer correctly saved and retrieved")
    
    if session2_reloaded.get('answers') and session2_reloaded['answers'][0]:
        saved_answer2 = session2_reloaded['answers'][0]['text']
        assert saved_answer2 == answer2, f"Session 2 answer mismatch: expected '{answer2}', got '{saved_answer2}'"
        assert session2_reloaded['answers'][0]['session_id'] == session2_id, "Session 2 answer has wrong session_id"
        print("✅ Session 2 answer correctly saved and retrieved")
    
    return session1_id, session2_id


def test_feedback_isolation():
    """Test that feedback is properly isolated between sessions"""
    print("\n🧪 Testing Feedback Isolation...")
    
    manager = InterviewPracticeManager()
    
    # Create test sessions
    session1_id = manager.create_session("FeedbackUser1", "Technical", 2)
    session2_id = manager.create_session("FeedbackUser2", "Behavioral", 2)
    
    # Save answers
    answer1 = "Technical answer for session 1"
    answer2 = "Behavioral answer for session 2"
    
    manager.save_answer(session1_id, 0, answer1)
    manager.save_answer(session2_id, 0, answer2)
    
    # Create mock feedback
    feedback1 = {
        "raw_feedback": "Good technical answer with specific examples.",
        "score": 4,
        "timestamp": datetime.now().isoformat(),
        "generation_id": str(uuid.uuid4())
    }
    
    feedback2 = {
        "raw_feedback": "Strong behavioral response using STAR method.",
        "score": 5,
        "timestamp": datetime.now().isoformat(),
        "generation_id": str(uuid.uuid4())
    }
    
    # Save feedback
    success1 = manager.save_feedback(session1_id, 0, feedback1)
    success2 = manager.save_feedback(session2_id, 0, feedback2)
    
    assert success1, "Failed to save feedback for session 1"
    assert success2, "Failed to save feedback for session 2"
    
    print("✅ Feedback saved for both sessions")
    
    # Reload and verify feedback isolation
    session1_reloaded = manager.load_session(session1_id)
    session2_reloaded = manager.load_session(session2_id)
    
    feedback1_saved = session1_reloaded['feedback'][0]
    feedback2_saved = session2_reloaded['feedback'][0]
    
    # Verify feedback content matches
    assert feedback1_saved['raw_feedback'] == feedback1['raw_feedback'], "Session 1 feedback content mismatch"
    assert feedback2_saved['raw_feedback'] == feedback2['raw_feedback'], "Session 2 feedback content mismatch"
    
    # Verify feedback has correct session IDs
    assert feedback1_saved['session_id'] == session1_id, "Session 1 feedback has wrong session_id"
    assert feedback2_saved['session_id'] == session2_id, "Session 2 feedback has wrong session_id"
    
    # Verify feedback has correct question indices
    assert feedback1_saved['question_index'] == 0, "Session 1 feedback has wrong question_index"
    assert feedback2_saved['question_index'] == 0, "Session 2 feedback has wrong question_index"
    
    print("✅ Feedback properly isolated between sessions")
    
    return session1_id, session2_id


def test_session_stats():
    """Test session statistics calculation"""
    print("\n🧪 Testing Session Statistics...")
    
    manager = InterviewPracticeManager()
    
    # Create a test session
    session_id = manager.create_session("StatsUser", "Technical", 3)
    
    # Save some answers
    manager.save_answer(session_id, 0, "First answer")
    manager.save_answer(session_id, 2, "Third answer")  # Skip question 1
    
    # Add some feedback
    feedback = {
        "score": 4,
        "raw_feedback": "Good answer",
        "timestamp": datetime.now().isoformat()
    }
    manager.save_feedback(session_id, 0, feedback)
    
    feedback2 = {
        "score": 3,
        "raw_feedback": "Needs improvement", 
        "timestamp": datetime.now().isoformat()
    }
    manager.save_feedback(session_id, 2, feedback2)
    
    # Calculate stats
    session_data = manager.load_session(session_id)
    stats = manager.calculate_session_stats(session_data)
    
    # Verify stats
    assert stats['total_questions'] == 3, f"Expected 3 total questions, got {stats['total_questions']}"
    assert stats['answered_questions'] == 2, f"Expected 2 answered questions, got {stats['answered_questions']}"
    expected_completion = 200/3  # 66.666...
    assert abs(stats['completion_rate'] - expected_completion) < 0.01, f"Expected ~66.67% completion rate, got {stats['completion_rate']}"
    assert abs(stats['average_score'] - 3.5) < 0.1, f"Expected average score ~3.5, got {stats['average_score']}"
    
    print(f"✅ Stats calculated correctly: {stats}")
    
    return session_id


def test_concurrent_sessions():
    """Test handling multiple concurrent sessions"""
    print("\n🧪 Testing Concurrent Session Handling...")
    
    manager = InterviewPracticeManager()
    
    # Create multiple sessions for the same user
    sessions = []
    for i in range(3):
        session_id = manager.create_session("ConcurrentUser", "Technical", 2)
        sessions.append(session_id)
        print(f"✅ Created concurrent session {i+1}: {session_id[:8]}")
    
    # Add different answers to each session
    for i, session_id in enumerate(sessions):
        answer = f"Answer for concurrent session {i+1}"
        success = manager.save_answer(session_id, 0, answer)
        assert success, f"Failed to save answer for session {i+1}"
    
    # Verify each session has the correct answer
    for i, session_id in enumerate(sessions):
        session_data = manager.load_session(session_id)
        saved_answer = session_data['answers'][0]['text']
        expected_answer = f"Answer for concurrent session {i+1}"
        assert saved_answer == expected_answer, f"Session {i+1} has wrong answer: expected '{expected_answer}', got '{saved_answer}'"
        print(f"✅ Concurrent session {i+1} has correct isolated data")
    
    return sessions


def cleanup_test_sessions(session_ids):
    """Clean up test session files"""
    print(f"\n🧹 Cleaning up {len(session_ids)} test sessions...")
    
    sessions_dir = Path("interview_sessions")
    cleaned = 0
    
    for session_id in session_ids:
        session_file = sessions_dir / f"{session_id}.json"
        if session_file.exists():
            session_file.unlink()
            cleaned += 1
    
    print(f"✅ Cleaned up {cleaned} test session files")


def main():
    """Run all tests"""
    print("🚀 Starting Interview Practice Session Management Tests")
    print("=" * 60)
    
    all_session_ids = []
    
    try:
        # Test 1: Session Isolation
        session1, session2 = test_session_isolation()
        all_session_ids.extend([session1, session2])
        
        # Test 2: Feedback Isolation  
        feedback_session1, feedback_session2 = test_feedback_isolation()
        all_session_ids.extend([feedback_session1, feedback_session2])
        
        # Test 3: Session Statistics
        stats_session = test_session_stats()
        all_session_ids.append(stats_session)
        
        # Test 4: Concurrent Sessions
        concurrent_sessions = test_concurrent_sessions()
        all_session_ids.extend(concurrent_sessions)
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED! Session management is working correctly.")
        print("✅ No session mixing detected")
        print("✅ Data isolation maintained")
        print("✅ Feedback properly attributed")
        print("✅ Statistics calculated correctly")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return False
        
    except Exception as e:
        print(f"\n💥 UNEXPECTED ERROR: {e}")
        return False
        
    finally:
        # Clean up test sessions
        if all_session_ids:
            cleanup_test_sessions(all_session_ids)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)