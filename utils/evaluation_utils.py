from fpdf import FPDF
import os
import tempfile
import uuid
from datetime import datetime

def generate_interview_report(evaluation, interview_mode, difficulty, user_data):
    report = FPDF()
    report.add_page()
    report.set_font("Arial", size=12)
    
    # Title
    report.set_font("Arial", 'B', 16)
    report.cell(0, 10, "Interview Preparation Report", ln=True, align='C')
    report.ln(10)
    
    # Interview details
    report.set_font("Arial", 'B', 12)
    report.cell(0, 10, f"Interview Mode: {interview_mode}", ln=True)
    report.cell(0, 10, f"Difficulty Level: {difficulty}", ln=True)
    report.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    report.ln(10)
    
    # Overall Score
    report.set_font("Arial", 'B', 14)
    report.cell(0, 10, "Overall Score", ln=True)
    report.set_font("Arial", size=12)
    report.cell(0, 10, f"Knowledge: {evaluation['score']['knowledge']}/100", ln=True)
    report.cell(0, 10, f"Communication: {evaluation['score']['communication']}/100", ln=True)
    report.cell(0, 10, f"Confidence: {evaluation['score']['confidence']}/100", ln=True)
    report.cell(0, 10, f"Overall: {evaluation['score']['overall']}/100", ln=True)
    report.ln(10)
    
    # Feedback
    report.set_font("Arial", 'B', 14)
    report.cell(0, 10, "Feedback", ln=True)
    report.set_font("Arial", size=12)
    report.multi_cell(0, 10, "Strengths:")
    for strength in evaluation['feedback']['strengths']:
        report.cell(0, 10, f"- {strength}", ln=True)
    
    report.multi_cell(0, 10, "Areas for Improvement:")
    for improvement in evaluation['feedback']['improvements']:
        report.cell(0, 10, f"- {improvement}", ln=True)
    
    report.ln(10)
    report.multi_cell(0, 10, "Detailed Feedback:")
    report.multi_cell(0, 10, evaluation['feedback']['detailed_feedback'])
    report.ln(10)
    
    # Voice Analysis
    report.set_font("Arial", 'B', 14)
    report.cell(0, 10, "Voice Analysis", ln=True)
    report.set_font("Arial", size=12)
    report.cell(0, 10, f"Clarity: {evaluation['voice_analysis']['clarity']}/100", ln=True)
    report.cell(0, 10, f"Pace: {evaluation['voice_analysis']['pace']}", ln=True)
    
    report.multi_cell(0, 10, "Confidence Indicators:")
    for indicator in evaluation['voice_analysis']['confidence_indicators']:
        report.cell(0, 10, f"- {indicator}", ln=True)
    
    report.multi_cell(0, 10, "Filler Words Detected:")
    for word in evaluation['voice_analysis']['filler_words']:
        report.cell(0, 10, f"- {word}", ln=True)
    
    # Resume Insights
    if 'resume_analysis' in user_data:
        report.ln(10)
        report.set_font("Arial", 'B', 14)
        report.cell(0, 10, "Resume Insights", ln=True)
        report.set_font("Arial", size=12)
        
        report.multi_cell(0, 10, "Suggested Improvements:")
        for improvement in user_data['resume_analysis']['improvements']:
            report.cell(0, 10, f"- {improvement}", ln=True)
    
    # Save to temporary file
    temp_file = os.path.join(tempfile.gettempdir(), f"interview_report_{uuid.uuid4().hex[:8]}.pdf")
    report.output(temp_file)
    return temp_file