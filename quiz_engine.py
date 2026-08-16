"""
QuizGenius AI - Quiz Engine
Core backend logic for generating quizzes using Google's Gemini LLM.
"""

import json
import re
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ─── Load Environment Variables ───
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY or GEMINI_API_KEY == "paste_your_api_key_here":
    raise ValueError(
        "GEMINI_API_KEY is missing or not set. "
        "Please add your key to the .env file."
    )

MODEL_NAME = os.getenv("MODEL_NAME", default="gemini-2.5-flash-lite")


# ─── Gemini Client Setup ───
client = genai.Client(api_key=GEMINI_API_KEY)

# ─── Prompt Template ───
PROMPT_TEMPLATE = """
You are a Quiz Master. Generate a {num_questions}-question multiple-choice quiz about: "{topic}".

RULES:
1. Difficulty: {difficulty}.
2. Provide 4 options (A, B, C, D) for each question.
3. Mark the correct answer clearly.
4. Provide a short explanation for the correct answer.
5. Each question must be unique and non-repetitive.

OUTPUT FORMAT:
Return raw JSON with this structure:
{{
  "quiz_title": "A catchy title",
  "questions": [
    {{
      "id": 1,
      "text": "The question text?",
      "options": {{
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      }},
      "correct_option": "B",
      "explanation": "Why B is correct..."
    }}
  ]
}}
"""

# ─── Validation ───
VALID_DIFFICULTIES = ["Easy", "Intermediate", "Hard"]
MAX_TOPIC_LENGTH = 200
MAX_QUESTIONS = 10
MIN_QUESTIONS = 1


def validate_inputs(topic: str, num_questions: int, difficulty: str) -> str | None:
    """
    Validate user inputs before sending to the LLM.
    Returns an error message string if invalid, or None if all inputs are valid.
    """
    if not topic or not topic.strip():
        return "Topic cannot be empty."

    if len(topic.strip()) > MAX_TOPIC_LENGTH:
        return f"Topic is too long. Please keep it under {MAX_TOPIC_LENGTH} characters."

    if not MIN_QUESTIONS <= num_questions <= MAX_QUESTIONS:
        return f"Number of questions must be between {MIN_QUESTIONS} and {MAX_QUESTIONS}."

    if difficulty not in VALID_DIFFICULTIES:
        return f"Difficulty must be one of: {', '.join(VALID_DIFFICULTIES)}."

    return None


# ─── Quiz Generation ───
def generate_quiz(
            topic: str,
            num_questions: int = 3,
            difficulty: str = "Intermediate",
            ) -> dict | None:
    """
    Generate a quiz using the Gemini LLM.

    Args:
        topic: The subject for the quiz.
        num_questions: How many questions to generate (1-10).
        difficulty: One of 'Easy', 'Intermediate', or 'Hard'.

    Returns:
        A dict with quiz_title and questions list, or None on failure.
    """
    # Validate
    error = validate_inputs(topic, num_questions, difficulty)
    if error:
        raise ValueError(error)

    # Build prompt
    prompt = PROMPT_TEMPLATE.format(
        topic=topic.strip(),
        num_questions=num_questions,
        difficulty=difficulty,
    )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        raw_text = response.text

        # Extract JSON from markdown code block if present
        match = re.search(r"```(?:json)?\s*({.*})\s*```", raw_text, re.DOTALL)
        json_string = match.group(1) if match else raw_text

        # Strip invalid control characters
        cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", json_string)

        quiz_data = json.loads(cleaned)

        # Basic structure validation
        if "questions" not in quiz_data:
            raise ValueError("LLM response missing 'questions' key.")

        return quiz_data

    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse quiz JSON from LLM: {e}")
    except Exception as e:
        raise RuntimeError(f"Quiz generation failed: {e}")
    
