import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.data_utils import initialize_session_state
from utils.ui_utils import display_custom_css

def history_app():
    # Initialize session state
    initialize_session_state()
    
    # Display custom CSS
    display_custom_css()
    
    st.markdown("<h1 class='main-header'>Interview History & Analytics</h1>", unsafe_allow_html=True)
    
    if not st.session_state.interview_history:
        st.info("No interview history available yet. Complete some interviews to see your progress.")
    else:
        # Display progress charts
        st.subheader("📈 Performance Trends")
        
        # Prepare data for charts
        dates = [interview["date"] for interview in st.session_state.interview_history]
        overall_scores = [interview["evaluation"]["score"]["overall"] for interview in st.session_state.interview_history]
        knowledge_scores = [interview["evaluation"]["score"]["knowledge"] for interview in st.session_state.interview_history]
        communication_scores = [interview["evaluation"]["score"]["communication"] for interview in st.session_state.interview_history]
        confidence_scores = [interview["evaluation"]["score"]["confidence"] for interview in st.session_state.interview_history]
        
        # Create a DataFrame for easier plotting
        df = pd.DataFrame({
            "Date": dates,
            "Overall Score": overall_scores,
            "Knowledge": knowledge_scores,
            "Communication": communication_scores,
            "Confidence": confidence_scores
        })
        
        # Convert date strings to datetime objects
        df["Date"] = pd.to_datetime(df["Date"])
        
        # Overall Score Trend
        st.subheader("Overall Score Trend")
        fig = px.line(df, x="Date", y="Overall Score", 
                      title="Your Interview Performance Over Time",
                      labels={"Overall Score": "Score (0-100)", "Date": "Interview Date"},
                      markers=True)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        # Detailed Scores Comparison
        st.subheader("Detailed Scores Comparison")
        fig2 = go.Figure()
        
        fig2.add_trace(go.Scatter(x=df["Date"], y=df["Knowledge"], 
                                  mode='lines+markers', name='Knowledge'))
        fig2.add_trace(go.Scatter(x=df["Date"], y=df["Communication"], 
                                  mode='lines+markers', name='Communication'))
        fig2.add_trace(go.Scatter(x=df["Date"], y=df["Confidence"], 
                                  mode='lines+markers', name='Confidence'))
        
        fig2.update_layout(title='Breakdown of Your Scores',
                          xaxis_title='Interview Date',
                          yaxis_title='Score (0-100)',
                          height=400)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Interview Mode Distribution
        st.subheader("Interview Mode Distribution")
        mode_counts = df.groupby(df["Date"].dt.strftime("%Y-%m-%d")).size().reset_index(name="Count")
        fig3 = px.bar(mode_counts, x="Date", y="Count", 
                     title="Number of Interviews by Date",
                     labels={"Count": "Number of Interviews", "Date": "Interview Date"})
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)
        
        # Weak Areas Analysis
        st.subheader("🔍 Weak Areas Analysis")
        
        # Calculate average scores
        avg_knowledge = sum(knowledge_scores) / len(knowledge_scores)
        avg_communication = sum(communication_scores) / len(communication_scores)
        avg_confidence = sum(confidence_scores) / len(confidence_scores)
        
        # Find the lowest score
        lowest_score = min(avg_knowledge, avg_communication, avg_confidence)
        
        if lowest_score == avg_knowledge:
            weak_area = "Knowledge"
            suggestion = "Focus on improving your technical knowledge and understanding of fundamental concepts."
        elif lowest_score == avg_communication:
            weak_area = "Communication"
            suggestion = "Work on structuring your answers more clearly and communicating your thoughts effectively."
        else:
            weak_area = "Confidence"
            suggestion = "Practice speaking with more confidence and reduce filler words."
        
        st.write(f"Your weakest area is **{weak_area}**. {suggestion}")
        
        # Display interview history
        st.subheader("📝 Interview History")
        
        for i, interview in enumerate(reversed(st.session_state.interview_history)):
            with st.expander(f"{interview['date']} - {interview['mode']} Interview ({interview['difficulty']})"):
                st.write(f"**Company Template:** {interview['company_template']}")
                st.write(f"**Overall Score:** {interview['evaluation']['score']['overall']}/100")
                
                # Show questions and answers
                for j, (question, answer) in enumerate(zip(interview['questions'], interview['answers'])):
                    st.write(f"**Q{j+1}:** {question['question']}")
                    st.write(f"**A{j+1}:** {answer['answer']}")
                    st.write("---")