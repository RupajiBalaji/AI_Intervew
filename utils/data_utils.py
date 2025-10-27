import streamlit as st
from datetime import datetime
from config import BADGE_DEFINITIONS

def initialize_session_state():
    if 'interview_started' not in st.session_state:
        st.session_state.interview_started = False
    if 'questions' not in st.session_state:
        st.session_state.questions = []
    if 'current_question_index' not in st.session_state:
        st.session_state.current_question_index = 0
    if 'answers' not in st.session_state:
        st.session_state.answers = []
    if 'evaluation' not in st.session_state:
        st.session_state.evaluation = None
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    if 'interview_mode' not in st.session_state:
        st.session_state.interview_mode = "Technical"
    if 'difficulty' not in st.session_state:
        st.session_state.difficulty = "Intermediate"
    if 'interview_history' not in st.session_state:
        st.session_state.interview_history = []
    if 'badges' not in st.session_state:
        st.session_state.badges = []
    if 'streak' not in st.session_state:
        st.session_state.streak = 0
    if 'last_interview_date' not in st.session_state:
        st.session_state.last_interview_date = None
    if 'company_template' not in st.session_state:
        st.session_state.company_template = "Generic"
    if 'adaptive_difficulty' not in st.session_state:
        st.session_state.adaptive_difficulty = False

def update_badges_and_streaks(evaluation):
    # Update streak
    today = datetime.now().date()
    if st.session_state.last_interview_date:
        last_date = datetime.strptime(st.session_state.last_interview_date, "%Y-%m-%d").date()
        if (today - last_date).days == 1:
            st.session_state.streak += 1
        elif (today - last_date).days > 1:
            st.session_state.streak = 1
    else:
        st.session_state.streak = 1
    
    st.session_state.last_interview_date = today.strftime("%Y-%m-%d")
    
    # Award badges based on performance
    overall_score = evaluation['score']['overall']
    communication_score = evaluation['score']['communication']
    confidence_score = evaluation['score']['confidence']
    
    # High score badge
    if overall_score >= 90 and "High Achiever" not in st.session_state.badges:
        st.session_state.badges.append("High Achiever")
    
    # Streak badges
    if st.session_state.streak >= 3 and "3-Day Streak" not in st.session_state.badges:
        st.session_state.badges.append("3-Day Streak")
    
    if st.session_state.streak >= 7 and "Week Warrior" not in st.session_state.badges:
        st.session_state.badges.append("Week Warrior")
    
    # Difficulty badges
    if st.session_state.difficulty == "Advanced" and overall_score >= 80 and "Advanced Master" not in st.session_state.badges:
        st.session_state.badges.append("Advanced Master")
    
    # Interview mode badges
    if st.session_state.interview_mode == "Technical" and overall_score >= 85 and "Tech Expert" not in st.session_state.badges:
        st.session_state.badges.append("Tech Expert")
    
    if st.session_state.interview_mode == "HR" and overall_score >= 85 and "People Person" not in st.session_state.badges:
        st.session_state.badges.append("People Person")
    
    # Communication badge
    if communication_score >= 90 and "Clear Communicator" not in st.session_state.badges:
        st.session_state.badges.append("Clear Communicator")
    
    # Confidence improvement badge (check if confidence improved from previous interviews)
    if len(st.session_state.interview_history) > 0:
        prev_confidence = st.session_state.interview_history[-1]['evaluation']['score']['confidence']
        if confidence_score >= prev_confidence + 10 and "Confidence Builder" not in st.session_state.badges:
            st.session_state.badges.append("Confidence Builder")

def save_to_history():
    interview_data = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": st.session_state.interview_mode,
        "difficulty": st.session_state.difficulty,
        "company_template": st.session_state.company_template,
        "questions": st.session_state.questions,
        "answers": st.session_state.answers,
        "evaluation": st.session_state.evaluation
    }
    
    st.session_state.interview_history.append(interview_data)
    
    # Keep only the last 10 interviews in history
    if len(st.session_state.interview_history) > 10:
        st.session_state.interview_history = st.session_state.interview_history[-10:]