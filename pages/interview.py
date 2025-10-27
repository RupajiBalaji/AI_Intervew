import streamlit as st
import datetime
from utils.gemini_utils import generate_questions, evaluate_answer, get_adaptive_difficulty
from utils.audio_utils import text_to_speech, speech_to_text, analyze_voice_text
from utils.data_utils import initialize_session_state, update_badges_and_streaks, save_to_history
from utils.evaluation_utils import generate_interview_report
from utils.ui_utils import display_custom_css
from components.metric_card import metric_card
from config import COMPANY_TEMPLATES, DIFFICULTY_LEVELS

def interview_app():
    # Initialize session state
    initialize_session_state()
    
    # Display custom CSS
    display_custom_css()
    
    st.markdown("<h1 class='main-header'>Interview Session</h1>", unsafe_allow_html=True)
    
    if not st.session_state.interview_started:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.header("⚙️ Interview Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Interview Mode")
            interview_mode = st.radio(
                "Select interview mode:",
                ["Technical", "HR", "Mock Panel"],
                index=0 if st.session_state.interview_mode == "Technical" else 1
            )
            
            st.subheader("Difficulty Level")
            difficulty = st.select_slider(
                "Select difficulty level:",
                options=["Beginner", "Intermediate", "Advanced"],
                value=st.session_state.difficulty
            )
            
            st.write(DIFFICULTY_LEVELS[difficulty])
            
            st.subheader("Adaptive Difficulty")
            adaptive_difficulty = st.checkbox(
                "Enable adaptive difficulty (AI adjusts based on your performance)",
                value=st.session_state.adaptive_difficulty
            )
        
        with col2:
            st.subheader("Company Template")
            company_template = st.selectbox(
                "Select company template:",
                list(COMPANY_TEMPLATES.keys()),
                index=list(COMPANY_TEMPLATES.keys()).index(st.session_state.company_template)
            )
            
            template_info = COMPANY_TEMPLATES[company_template]
            st.write(f"**Tech Style:** {template_info['tech_style']}")
            st.write(f"**HR Style:** {template_info['hr_style']}")
        
        if st.button("Start Interview"):
            # Save settings to session state
            st.session_state.interview_mode = interview_mode
            st.session_state.difficulty = difficulty
            st.session_state.company_template = company_template
            st.session_state.adaptive_difficulty = adaptive_difficulty
            
            # Generate questions
            with st.spinner("Generating interview questions..."):
                skills = st.session_state.user_data.get('skills', [])
                projects = st.session_state.user_data.get('projects', [])
                
                try:
                    st.session_state.questions = generate_questions(
                        interview_mode, difficulty, skills, projects, company_template
                    )
                    
                    if not st.session_state.questions:
                        st.error("Failed to generate questions. Please try again.")
                        return
                except Exception as e:
                    st.error(f"Error generating questions: {str(e)}")
                    return
            
            # Reset interview state
            st.session_state.current_question_index = 0
            st.session_state.answers = []
            st.session_state.interview_started = True
            
            st.success("Interview started! Good luck!")
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    else:
        # Interview in progress
        if st.session_state.current_question_index < len(st.session_state.questions):
            current_question = st.session_state.questions[st.session_state.current_question_index]
            
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.header(f"Question {st.session_state.current_question_index + 1} of {len(st.session_state.questions)}")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Category:** {current_question['category']}")
                st.write(f"**Difficulty:** {current_question['difficulty']}")
                
                st.markdown("### Question:")
                st.write(current_question['question'])
                
                # Generate audio for the question
                # For mock panel, use different voice types based on question type
                voice_type = "default"
                if st.session_state.interview_mode == "Mock Panel" and "type" in current_question:
                    voice_type = current_question["type"].lower()
                
                try:
                    audio_file = text_to_speech(current_question['question'], voice_type=voice_type)
                    st.audio(audio_file, format='audio/mp3')
                    st.write("🔊 Question played above. You can also read it.")
                except Exception as e:
                    st.warning(f"Could not generate audio for question: {str(e)}")
                
                # Answer input
                st.markdown("### Your Answer:")
                
                answer_method = st.radio("How would you like to answer?", ["Voice", "Text"])
                
                if answer_method == "Voice":
                    if st.button("🎤 Record Answer"):
                        try:
                            answer = speech_to_text()
                            if answer:
                                # Analyze voice text for filler words, clarity, etc.
                                voice_analysis = analyze_voice_text(answer)
                                
                                st.session_state.answers.append({
                                    "question": current_question['question'],
                                    "answer": answer,
                                    "category": current_question['category'],
                                    "difficulty": current_question['difficulty'],
                                    "voice_analysis": voice_analysis
                                })
                                
                                # Move to next question
                                st.session_state.current_question_index += 1
                                st.rerun()
                            else:
                                st.warning("No speech detected. Please try again.")
                        except Exception as e:
                            st.error(f"Error recording speech: {str(e)}")
                else:
                    answer = st.text_area("Type your answer here:", height=150)
                    
                    if st.button("Submit Answer"):
                        if answer and answer.strip():
                            # For text answers, don't perform voice analysis
                            # Instead, analyze text for clarity and structure
                            text_analysis = {
                                "clarity": 80,  # Default value
                                "confidence_indicators": ["Structured response"],
                                "filler_words": [],  # Empty for text
                                "pace": "N/A"  # Not applicable for text
                            }
                            
                            st.session_state.answers.append({
                                "question": current_question['question'],
                                "answer": answer,
                                "category": current_question['category'],
                                "difficulty": current_question['difficulty'],
                                "voice_analysis": text_analysis
                            })
                            
                            # Move to next question
                            st.session_state.current_question_index += 1
                            st.rerun()
                        else:
                            st.warning("Please provide an answer before submitting.")
            
            with col2:
                metric_card(st.session_state.current_question_index + 1, "Current Question")
                metric_card(len(st.session_state.questions), "Total Questions")
                
                if st.button("End Interview Early"):
                    if st.session_state.answers:
                        # Evaluate answers
                        with st.spinner("Evaluating your answers..."):
                            try:
                                # Combine all answers for evaluation
                                combined_answers = ""
                                for qa in st.session_state.answers:
                                    combined_answers += f"Question: {qa['question']}\nAnswer: {qa['answer']}\n\n"
                                
                                # Generate evaluation
                                st.session_state.evaluation = evaluate_answer(
                                    "Combined interview questions and answers",
                                    combined_answers,
                                    st.session_state.interview_mode,
                                    st.session_state.difficulty
                                )
                                
                                # Update badges and streaks
                                update_badges_and_streaks(st.session_state.evaluation)
                                
                                # Save to history
                                save_to_history()
                                
                                st.session_state.interview_started = False
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error evaluating answers: {str(e)}")
                    else:
                        st.warning("Please answer at least one question before ending the interview.")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        else:
            # Interview completed
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.header("🎉 Interview Completed!")
            
            # Evaluate answers
            with st.spinner("Evaluating your answers..."):
                try:
                    # Combine all answers for evaluation
                    combined_answers = ""
                    for qa in st.session_state.answers:
                        combined_answers += f"Question: {qa['question']}\nAnswer: {qa['answer']}\n\n"
                    
                    # Generate evaluation
                    st.session_state.evaluation = evaluate_answer(
                        "Combined interview questions and answers",
                        combined_answers,
                        st.session_state.interview_mode,
                        st.session_state.difficulty
                    )
                    
                    # Update badges and streaks
                    update_badges_and_streaks(st.session_state.evaluation)
                    
                    # Save to history
                    save_to_history()
                except Exception as e:
                    st.error(f"Error evaluating answers: {str(e)}")
                    st.session_state.evaluation = {
                        "score": {"knowledge": 0, "communication": 0, "confidence": 0, "overall": 0},
                        "feedback": {"strengths": [], "improvements": [], "detailed_feedback": "Error in evaluation"},
                        "voice_analysis": {"clarity": 0, "confidence_indicators": [], "filler_words": [], "pace": "N/A"}
                    }
            
            # Display results
            st.subheader("📊 Your Performance")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                metric_card(st.session_state.evaluation['score']['knowledge'], "Knowledge")
            
            with col2:
                metric_card(st.session_state.evaluation['score']['communication'], "Communication")
            
            with col3:
                metric_card(st.session_state.evaluation['score']['confidence'], "Confidence")
            
            with col4:
                metric_card(st.session_state.evaluation['score']['overall'], "Overall Score")
            
            # Feedback
            st.subheader("💬 Feedback")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Strengths")
                if st.session_state.evaluation['feedback']['strengths']:
                    for strength in st.session_state.evaluation['feedback']['strengths']:
                        st.write(f"- {strength}")
                else:
                    st.write("No specific strengths identified.")
            
            with col2:
                st.markdown("#### Areas for Improvement")
                if st.session_state.evaluation['feedback']['improvements']:
                    for improvement in st.session_state.evaluation['feedback']['improvements']:
                        st.write(f"- {improvement}")
                else:
                    st.write("No specific areas for improvement identified.")
            
            st.markdown("#### Detailed Feedback")
            st.write(st.session_state.evaluation['feedback']['detailed_feedback'])
            
            # Voice Analysis
            st.subheader("🗣️ Voice Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Clarity:** {st.session_state.evaluation['voice_analysis']['clarity']}/100")
                st.write(f"**Pace:** {st.session_state.evaluation['voice_analysis']['pace']}")
                
                st.write("**Confidence Indicators:**")
                if st.session_state.evaluation['voice_analysis']['confidence_indicators']:
                    for indicator in st.session_state.evaluation['voice_analysis']['confidence_indicators']:
                        st.write(f"- {indicator}")
                else:
                    st.write("No specific confidence indicators identified.")
            
            with col2:
                st.write("**Filler Words Detected:**")
                if st.session_state.evaluation['voice_analysis']['filler_words']:
                    for word in st.session_state.evaluation['voice_analysis']['filler_words']:
                        st.write(f"- {word}")
                else:
                    st.write("No filler words detected.")
            
            # Resume Insights
            if 'resume_analysis' in st.session_state.user_data:
                st.subheader("📄 Resume Insights")
                
                st.write("**Suggested Improvements:**")
                if st.session_state.user_data['resume_analysis']['improvements']:
                    for improvement in st.session_state.user_data['resume_analysis']['improvements']:
                        st.write(f"- {improvement}")
                else:
                    st.write("No specific improvements suggested.")
            
            # Adaptive difficulty suggestion
            if st.session_state.adaptive_difficulty:
                st.subheader("🔄 Adaptive Difficulty")
                
                suggested_difficulty = get_adaptive_difficulty(
                    st.session_state.difficulty, 
                    st.session_state.evaluation
                )
                
                if suggested_difficulty != st.session_state.difficulty:
                    st.write(f"Based on your performance, we recommend trying the **{suggested_difficulty}** difficulty level next time.")
                else:
                    st.write(f"Your performance is well-matched to the **{st.session_state.difficulty}** difficulty level.")
            
            # Download report
            st.subheader("📥 Download Report")
            
            if st.button("Generate PDF Report"):
                try:
                    report_file = generate_interview_report(
                        st.session_state.evaluation,
                        st.session_state.interview_mode,
                        st.session_state.difficulty,
                        st.session_state.user_data
                    )
                    
                    with open(report_file, "rb") as f:
                        pdf_data = f.read()
                    
                    st.download_button(
                        label="Download PDF Report",
                        data=pdf_data,
                        file_name=f"interview_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Error generating report: {str(e)}")
            
            # New interview button
            if st.button("Start New Interview"):
                st.session_state.interview_started = False
                st.rerun()
            
            st.markdown("</div>", unsafe_allow_html=True)