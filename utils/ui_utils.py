import streamlit as st

def display_custom_css():
    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            color: #1E88E5;
            text-align: center;
            margin-bottom: 1rem;
        }
        .card {
            background-color: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }
        .badge {
            display: inline-block;
            padding: 0.25rem 0.5rem;
            font-size: 0.875rem;
            font-weight: bold;
            color: white;
            background-color: #4CAF50;
            border-radius: 15px;
            margin-right: 0.5rem;
            margin-bottom: 0.5rem;
        }
        .badge-description {
            font-size: 0.75rem;
            color: #f8f9fa;
            margin-top: 0.25rem;
        }
        .stButton button {
            background-color: #1E88E5;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 0.5rem 1rem;
            font-weight: bold;
        }
        .stButton button:hover {
            background-color: #1565C0;
        }
        .metric-card {
            background-color: #E3F2FD;
            border-radius: 10px;
            padding: 15px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #1E88E5;
        }
        .metric-label {
            font-size: 0.9rem;
            color: #546E7A;
        }
    </style>
    """, unsafe_allow_html=True)

def display_sidebar():
    st.sidebar.title("🎤 AI Interview Coach")
    st.sidebar.image("https://img.freepik.com/free-vector/job-interview-concept-illustration_114360-8395.jpg", width=300)
    
    # Navigation
    page = st.sidebar.radio("Navigate", ["Home", "Interview", "History", "Resume Analyzer"])
    return page