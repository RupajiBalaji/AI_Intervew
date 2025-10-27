import streamlit as st
from utils.gemini_utils import analyze_resume, get_missing_keywords, get_resume_improvements
from utils.file_utils import extract_text_from_pdf, extract_text_from_doc
from utils.data_utils import initialize_session_state
from utils.ui_utils import display_custom_css

def resume_analyzer_app():
    # Initialize session state
    initialize_session_state()
    
    # Display custom CSS
    display_custom_css()
    
    st.markdown("<h1 class='main-header'>Resume Analyzer</h1>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("📄 Upload Your Resume")
    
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
        
        # Display analysis
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔍 Extracted Information")
            
            st.write("**Skills:**")
            st.write(", ".join(analysis['skills']) if analysis['skills'] else "No skills found")
            
            st.write("**Projects:**")
            for project in analysis['projects']:
                st.write(f"- {project}")
            
            st.write("**Experience:**")
            for exp in analysis['experience']:
                st.write(f"- {exp}")
            
            st.write("**Education:**")
            for edu in analysis['education']:
                st.write(f"- {edu}")
        
        with col2:
            st.subheader("💡 Suggested Improvements")
            
            for improvement in analysis['improvements']:
                st.write(f"- {improvement}")
            
            st.subheader("🎯 Missing Keywords")
            
            # Generate missing keywords
            missing_keywords = get_missing_keywords(text)
            
            for keyword in missing_keywords:
                if keyword.strip():
                    st.write(f"- {keyword.strip()}")
        
        # Resume improvement suggestions
        st.subheader("📝 Resume Improvement Suggestions")
        
        improvements = get_resume_improvements(text)
        st.write(improvements)
    
    st.markdown("</div>", unsafe_allow_html=True)