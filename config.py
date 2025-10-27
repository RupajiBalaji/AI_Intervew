# Configuration settings
import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Gemini API key - load from environment variables for security
# You can create a .env file in the same directory with: GEMINI_API_KEY=your_actual_key_here
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# If you don't want to use environment variables, you can uncomment and set the key directly:
# GEMINI_API_KEY = "your_actual_api_key_here"

# Company templates
COMPANY_TEMPLATES = {
    "Generic": {
        "tech_style": "balanced technical and theoretical questions",
        "hr_style": "standard behavioral questions"
    },
    "Google": {
        "tech_style": "algorithm-heavy, system design, and problem-solving focused questions",
        "hr_style": "Googliness (cultural fit) and leadership questions"
    },
    "Microsoft": {
        "tech_style": "product design, coding, and scenario-based technical questions",
        "hr_style": "teamwork, growth mindset, and customer obsession questions"
    },
    "Amazon": {
        "tech_style": "scalability, distributed systems, and practical coding questions",
        "hr_style": "Leadership Principles focused behavioral questions"
    },
    "Apple": {
        "tech_style": "attention to detail, user experience, and product-focused technical questions",
        "hr_style": "innovation, collaboration, and attention to detail questions"
    },
    "Infosys": {
        "tech_style": "practical and industry-specific technical questions",
        "hr_style": "cultural fit and adaptability questions"
    },
    "TCS": {
        "tech_style": "technical knowledge and problem-solving questions",
        "hr_style": "teamwork and communication skills questions"
    }
}

# Difficulty levels
DIFFICULTY_LEVELS = {
    "Beginner": "Focus on fundamental concepts and basic problem-solving",
    "Intermediate": "Include more complex scenarios and moderate problem-solving",
    "Advanced": "Challenging questions with deep technical concepts and complex problem-solving"
}

# Badge definitions
BADGE_DEFINITIONS = {
    "High Achiever": {"description": "Scored 90% or higher in an interview", "icon": "🏆"},
    "3-Day Streak": {"description": "Completed interviews for 3 consecutive days", "icon": "🔥"},
    "Week Warrior": {"description": "Completed interviews for 7 consecutive days", "icon": "🏅"},
    "Advanced Master": {"description": "Scored 80% or higher in Advanced difficulty", "icon": "🎓"},
    "Tech Expert": {"description": "Scored 85% or higher in Technical interview", "icon": "💻"},
    "People Person": {"description": "Scored 85% or higher in HR interview", "icon": "👥"},
    "Confidence Builder": {"description": "Improved confidence score by 10% or more", "icon": "😎"},
    "Clear Communicator": {"description": "Achieved 90% or higher in communication", "icon": "🗣️"}
}

# Filler words to track
FILLER_WORDS = ["um", "uh", "like", "you know", "actually", "so", "well", "right"]