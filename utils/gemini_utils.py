import google.generativeai as genai
import json
import streamlit as st
import google.api_core.exceptions
from config import GEMINI_API_KEY, COMPANY_TEMPLATES
from dotenv import load_dotenv

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)

# Initialize the model
model = genai.GenerativeModel("models/gemini-2.0-flash")

# --- Helper Function for API Calls ---
def _call_api_for_questions(prompt):
    """
    Helper function to call the Gemini API, parse the JSON response,
    and handle potential errors during the process.
    Returns the list of questions or None if an error occurs.
    """
    try:
        response = model.generate_content(prompt)
        json_text = response.text
        
        # Find JSON part in case there's extra text
        json_start = json_text.find('{')
        json_end = json_text.rfind('}') + 1
        
        if json_start == -1 or json_end == 0:
            # If no JSON structure is found, raise an error
            raise ValueError("No valid JSON object found in the API response.")
            
        json_str = json_text[json_start:json_end]
        parsed_data = json.loads(json_str)
        
        # Ensure the 'questions' key exists
        if "questions" not in parsed_data:
            raise KeyError("'questions' key not found in the parsed JSON.")
            
        return parsed_data["questions"]
        
    except (google.api_core.exceptions.GoogleAPICallError, json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"Error during API call or JSON parsing: {e}")
        return None  # Indicate failure to the calling function
    except Exception as e:
        print(f"An unexpected error occurred in _call_api_for_questions: {e}")
        return None

# --- Main Functions ---

def generate_questions(interview_mode, difficulty, skills=None, projects=None, company_template="Generic"):
    """
    Generates interview questions based on mode, difficulty, and candidate profile.
    """
    template_info = COMPANY_TEMPLATES.get(company_template, COMPANY_TEMPLATES["Generic"])

    # Helper to get fallback questions if API fails
    def get_fallback_questions(mode):
        if mode == "Technical":
            return [
                {"question": "Explain the concept of object-oriented programming.", "category": "Fundamentals", "difficulty": difficulty},
                {"question": "How would you optimize a slow-running algorithm?", "category": "Problem-solving", "difficulty": difficulty},
                {"question": "Describe a challenging technical problem you solved in a project.", "category": "Project Experience", "difficulty": difficulty},
                {"question": "What's the difference between SQL and NoSQL databases?", "category": "Knowledge", "difficulty": difficulty},
                {"question": "How do you ensure code quality and maintainability?", "category": "Best Practices", "difficulty": difficulty}
            ]
        else:  # HR
            return [
                {"question": "Tell me about yourself.", "category": "Introduction", "difficulty": difficulty},
                {"question": "Describe a situation where you had to work in a team.", "category": "Teamwork", "difficulty": difficulty},
                {"question": "How do you handle pressure and tight deadlines?", "category": "Stress Management", "difficulty": difficulty},
                {"question": "Where do you see yourself in five years?", "category": "Career Goals", "difficulty": difficulty},
                {"question": "Why should we hire you?", "category": "Self-assessment", "difficulty": difficulty}
            ]

    # --- Main Logic for Question Generation ---
    try:
        if interview_mode == "Technical":
            tech_style = template_info["tech_style"]
            prompt = f"""
            Generate 5 technical interview questions at {difficulty} level.
            Focus on {tech_style}.
            
            The candidate has the following skills: {skills if skills else "Not specified"}
            The candidate has worked on these projects: {projects if projects else "Not specified"}
            
            Each question should test different aspects:
            1. Knowledge of fundamental concepts
            2. Problem-solving ability
            3. Practical application of skills
            4. Project-related experience
            5. Advanced concepts (if difficulty is Intermediate or Advanced)
            
            Provide the questions in JSON format with the following structure:
            {{
                "questions": [
                    {{
                        "question": "Question text",
                        "category": "Category (e.g., Algorithms, System Design, etc.)",
                        "difficulty": "{difficulty}"
                    }}
                ]
            }}
            """
            questions = _call_api_for_questions(prompt)
            return questions if questions else get_fallback_questions("Technical")

        elif interview_mode == "HR":
            hr_style = template_info["hr_style"]
            prompt = f"""
            Generate 5 HR interview questions at {difficulty} level.
            Focus on {hr_style}.
            
            The candidate has the following skills: {skills if skills else "Not specified"}
            The candidate has worked on these projects: {projects if projects else "Not specified"}
            
            Each question should test different aspects:
            1. Behavioral tendencies
            2. Situational judgment
            3. Personality fit
            4. Teamwork and collaboration
            5. Motivation and career goals
            
            Provide the questions in JSON format with the following structure:
            {{
                "questions": [
                    {{
                        "question": "Question text",
                        "category": "Category (e.g., Teamwork, Leadership, etc.)",
                        "difficulty": "{difficulty}"
                    }}
                ]
            }}
            """
            questions = _call_api_for_questions(prompt)
            return questions if questions else get_fallback_questions("HR")

        else:  # Mock Panel Interview
            # Generate both technical and HR questions by calling the same function.
            # These recursive calls are now self-contained and have their own error handling.
            tech_questions = generate_questions("Technical", difficulty, skills, projects, company_template)
            hr_questions = generate_questions("HR", difficulty, skills, projects, company_template)
            
            # Interleave the questions
            panel_questions = []
            for i in range(max(len(tech_questions), len(hr_questions))):
                if i < len(tech_questions):
                    q = tech_questions[i].copy() # Use .copy() to avoid modifying original dicts
                    q["category"] = f"Technical: {q['category']}"
                    q["type"] = "Technical"
                    panel_questions.append(q)
                if i < len(hr_questions):
                    q = hr_questions[i].copy() # Use .copy() to avoid modifying original dicts
                    q["category"] = f"HR: {q['category']}"
                    q["type"] = "HR"
                    panel_questions.append(q)
            return panel_questions

    except Exception as e:
        # This is a final safety net for any unexpected errors in the main logic.
        print(f"A critical error occurred in generate_questions: {e}")
        # Return a generic set of questions as a last resort.
        return get_fallback_questions("HR")

def generate_follow_up(original_question, answer, difficulty):
    prompt = f"""
    Based on the candidate's answer to the question below, generate a relevant follow-up question.
    
    Original Question: {original_question}
    Candidate's Answer: {answer}
    Difficulty Level: {difficulty}
    
    The follow-up question should:
    1. Probe deeper into the candidate's understanding
    2. Address any gaps or ambiguities in their answer
    3. Be appropriate for the {difficulty} difficulty level
    
    Return only the follow-up question text without any additional formatting.
    """
    
    response = model.generate_content(prompt)
    return response.text.strip()

def evaluate_answer(question, answer, interview_mode, difficulty):
    prompt = f"""
    Evaluate the candidate's answer to the following interview question.
    
    Question: {question}
    Answer: {answer}
    Interview Mode: {interview_mode}
    Difficulty Level: {difficulty}
    
    Provide a comprehensive evaluation in JSON format with the following structure:
    {{
        "score": {{
            "knowledge": 0-100,
            "communication": 0-100,
            "confidence": 0-100,
            "overall": 0-100
        }},
        "feedback": {{
            "strengths": ["List of strengths in the answer"],
            "improvements": ["List of areas for improvement"],
            "detailed_feedback": "Detailed paragraph of feedback"
        }},
        "voice_analysis": {{
            "clarity": 0-100,
            "confidence_indicators": ["List of confidence indicators"],
            "filler_words": ["List of potential filler words detected"],
            "pace": "Appropriate/Too Fast/Too Slow"
        }}
    }}
    """
    
    response = model.generate_content(prompt)
    try:
        # Extract JSON from the response
        json_text = response.text
        # Find JSON part in case there's extra text
        json_start = json_text.find('{')
        json_end = json_text.rfind('}') + 1
        json_str = json_text[json_start:json_end]
        return json.loads(json_str)
    except Exception as e:
        print(f"Error evaluating answer: {e}")
        # Fallback evaluation
        return {
            "score": {"knowledge": 70, "communication": 70, "confidence": 70, "overall": 70},
            "feedback": {
                "strengths": ["Provided a structured answer"],
                "improvements": ["Add more specific examples"],
                "detailed_feedback": "The answer was satisfactory but could be improved with more specific examples and details."
            },
            "voice_analysis": {
                "clarity": 75,
                "confidence_indicators": ["Clear structure"],
                "filler_words": ["um", "uh"],
                "pace": "Appropriate"
            }
        }

def analyze_resume(text):
    prompt = f"""
    Analyze the following resume text and extract:
    1. Technical skills
    2. Projects
    3. Work experience
    4. Education
    5. Suggested improvements for the resume
    
    Resume text:
    {text}
    
    Provide the analysis in JSON format with the following keys:
    - skills: list of technical skills
    - projects: list of projects with descriptions
    - experience: list of work experiences
    - education: list of education details
    - improvements: list of suggested improvements
    """
    
    response = model.generate_content(prompt)
    try:
        # Extract JSON from the response
        json_text = response.text
        # Find JSON part in case there's extra text
        json_start = json_text.find('{')
        json_end = json_text.rfind('}') + 1
        json_str = json_text[json_start:json_end]
        return json.loads(json_str)
    except Exception as e:
        print(f"Error analyzing resume: {e}")
        # Fallback if JSON parsing fails
        return {
            "skills": [],
            "projects": [],
            "experience": [],
            "education": [],
            "improvements": ["Could not parse resume properly"]
        }

def get_missing_keywords(text):
    prompt = f"""
    Based on the following resume text, identify important keywords that are missing 
    but would be valuable for a technical professional in the candidate's field.
    
    Resume text:
    {text}
    
    Return a list of 5-10 missing keywords that would improve the resume.
    """
    
    response = model.generate_content(prompt)
    return response.text.strip().split('\n')

def get_resume_improvements(text):
    prompt = f"""
    Based on the following resume text, provide specific suggestions to improve the resume's 
    effectiveness for job applications. Focus on:
    1. Structure and formatting
    2. Content improvements
    3. Better phrasing for impact
    4. Highlighting achievements
    5. Tailoring for technical roles
    
    Resume text:
    {text}
    
    Provide detailed suggestions in a structured format.
    """
    
    response = model.generate_content(prompt)
    return response.text

def get_adaptive_difficulty(current_difficulty, evaluation):
    """
    Adjust difficulty based on candidate's performance.
    If overall score is high, increase difficulty; if low, decrease.
    """
    overall_score = evaluation['score']['overall']
    
    if overall_score >= 85 and current_difficulty != "Advanced":
        # Increase difficulty
        if current_difficulty == "Beginner":
            return "Intermediate"
        elif current_difficulty == "Intermediate":
            return "Advanced"
    elif overall_score < 60 and current_difficulty != "Beginner":
        # Decrease difficulty
        if current_difficulty == "Advanced":
            return "Intermediate"
        elif current_difficulty == "Intermediate":
            return "Beginner"
    
    # Keep current difficulty
    return current_difficulty