import speech_recognition as sr
from gtts import gTTS
import os
import tempfile
import uuid
from config import FILLER_WORDS

def text_to_speech(text, filename=None, voice_type="default"):
    """
    Convert text to speech and save as audio file.
    voice_type can be "default", "hr", or "tech" for different voices in mock panel
    """
    if filename is None:
        filename = os.path.join(tempfile.gettempdir(), f"question_{uuid.uuid4().hex[:8]}.mp3")
    
    # For different voice types, we can adjust the language or accent
    # Note: gTTS doesn't support multiple voices directly, so we'll use the same voice for now
    # In a more advanced implementation, you could use different TTS services or voice cloning
    
    tts = gTTS(text=text, lang='en', slow=False)
    tts.save(filename)
    return filename

def speech_to_text():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening... Please speak now.")
        audio = r.listen(source, timeout=5, phrase_time_limit=60)
    
    try:
        print("Processing your answer...")
        text = r.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        print("Sorry, I could not understand your answer. Please try again or type your answer.")
        return None
    except sr.RequestError as e:
        print(f"Error with speech recognition service; {e}")
        return None

def analyze_voice_text(text):
    """
    Analyze the text for voice characteristics like filler words, clarity, etc.
    """
    # Count filler words
    filler_words_found = []
    text_lower = text.lower()
    
    for filler in FILLER_WORDS:
        count = text_lower.count(filler)
        if count > 0:
            filler_words_found.extend([filler] * count)
    
    # Calculate clarity score based on structure and length
    clarity_score = 100
    
    # Reduce clarity for too short answers
    if len(text.split()) < 10:
        clarity_score -= 20
    
    # Reduce clarity for too many filler words
    if len(filler_words_found) > 5:
        clarity_score -= 15
    
    # Ensure clarity score is within bounds
    clarity_score = max(0, min(100, clarity_score))
    
    # Determine pace based on word count (this is a rough estimate)
    # In a real implementation, you would analyze the audio duration
    word_count = len(text.split())
    if word_count < 20:
        pace = "Too Slow"
    elif word_count > 100:
        pace = "Too Fast"
    else:
        pace = "Appropriate"
    
    # Confidence indicators (based on text analysis)
    confidence_indicators = []
    
    # Check for confident language
    confident_phrases = ["I am confident", "I believe", "I am sure", "I know", "I have experience"]
    for phrase in confident_phrases:
        if phrase.lower() in text_lower:
            confidence_indicators.append(f"Used confident language: '{phrase}'")
    
    # Check for hedging language
    hedging_phrases = ["I think", "maybe", "perhaps", "I'm not sure", "I guess"]
    hedging_count = 0
    for phrase in hedging_phrases:
        if phrase.lower() in text_lower:
            hedging_count += 1
    
    if hedging_count > 2:
        confidence_indicators.append("Used hedging language multiple times")
    
    return {
        "clarity": clarity_score,
        "pace": pace,
        "filler_words": list(set(filler_words_found)),  # Remove duplicates
        "confidence_indicators": confidence_indicators
    }