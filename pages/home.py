import streamlit as st
from utils.gemini_utils import analyze_resume
from utils.file_utils import extract_text_from_pdf, extract_text_from_doc
from utils.data_utils import initialize_session_state
from utils.ui_utils import display_custom_css
from components.badge import display_badges

def home_app():
    # Initialize session state
    initialize_session_state()
    
    # Display custom CSS
    display_custom_css()
    
    st.markdown("<h1 class='main-header'>AI Interview Preparation Platform</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.header("📝 Upload Resume")
        st.write("Upload your resume/CV in PDF or DOC format for personalized interview questions.")
        uploaded_file = st.file_uploader("Choose a file", type=["pdf", "doc", "docx"])
        
        if uploaded_file is not None:
            if uploaded_file.type == "application/pdf":
                text = extract_text_from_pdf(uploaded_file)
            else:  # DOC or DOCX
                text = extract_text_from_doc(uploaded_file)
            
            with st.spinner("Analyzing your resume..."):
                analysis = analyze_resume(text)
                st.session_state.user_data['resume_text'] = text
                st.session_state.user_data['resume_analysis'] = analysis
                st.session_state.user_data['skills'] = analysis['skills']
                st.session_state.user_data['projects'] = analysis['projects']
            
            st.success("Resume analyzed successfully!")
            st.write("**Extracted Skills:**")
            st.write(", ".join(analysis['skills']) if analysis['skills'] else "No skills found")
            
            st.write("**Projects:**")
            for project in analysis['projects']:
                st.write(f"- {project}")
            
            st.write("**Suggested Improvements:**")
            for improvement in analysis['improvements']:
                st.write(f"- {improvement}")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.header("🔧 Manual Input")
        st.write("Or manually enter your skills and projects.")
        
        skills_input = st.text_area("Your Skills (comma separated)", 
                                   value=", ".join(st.session_state.user_data.get('skills', [])))
        projects_input = st.text_area("Your Projects (one per line)", 
                                     value="\n".join(st.session_state.user_data.get('projects', [])))
        
        if st.button("Save Information"):
            st.session_state.user_data['skills'] = [skill.strip() for skill in skills_input.split(',') if skill.strip()]
            st.session_state.user_data['projects'] = [project.strip() for project in projects_input.split('\n') if project.strip()]
            st.success("Information saved successfully!")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col3:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.header("🏆 Achievements")
        
        if st.session_state.streak > 0:
            st.write(f"🔥 Current Streak: {st.session_state.streak} day(s)")
        
        display_badges()
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Features section
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("✨ Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Interview Modes")
        st.write("- **Technical Interview**: Domain-specific, project-related, and problem-solving questions")
        st.write("- **HR Interview**: Behavioral, situational, and personality-based questions")
        st.write("- **Mock Panel Interview**: Multiple AI voices (HR + Tech)")
        
        st.subheader("🎚️ Difficulty Levels")
        st.write("- **Beginner**: Fundamental concepts and basic problem-solving")
        st.write("- **Intermediate**: Complex scenarios and moderate problem-solving")
        st.write("- **Advanced**: Challenging questions with deep technical concepts")
    
    with col2:
        st.subheader("🗣️ Voice Interaction")
        st.write("- AI asks questions via voice output")
        st.write("- Answer via voice input (speech-to-text)")
        st.write("- Adaptive follow-up questions based on your responses")
        
        st.subheader("📊 Performance & Feedback")
        st.write("- Evaluation report with scores")
        st.write("- Resume insights & suggested improvements")
        st.write("- Voice analysis (clarity, confidence, filler words)")
        st.write("- Progress tracking with analytics dashboard")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # How it works
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("📋 How It Works")
    
    steps = [
        "Upload your resume or manually input your skills and projects",
        "Choose interview mode (Technical or HR)",
        "Select difficulty level (Beginner, Intermediate, or Advanced)",
        "Optionally select a company-specific template",
        "Start the voice-based interview",
        "Answer questions via voice or text input",
        "Receive detailed feedback and performance evaluation",
        "Track your progress over time"
    ]
    
    for i, step in enumerate(steps, 1):
        st.write(f"{i}. {step}")
    
    st.markdown("</div>", unsafe_allow_html=True)