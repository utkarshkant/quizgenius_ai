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

# ─── Gemini Client Setup ───
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-2.5-flash-lite"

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


# ─── Test Script ───
if __name__ == "__main__":
    print("=" * 50)
    print("🧪 QuizGenius AI - Backend Test")
    print("=" * 50)

    # --- Test 1: Input Validation ---
    print("\n📋 Test 1: Input Validation")

    validation_cases = [
        ("", 3, "Intermediate", "Empty topic"),
        ("A" * 250, 3, "Intermediate", "Topic too long"),
        ("Science", 0, "Intermediate", "Questions below minimum"),
        ("Science", 15, "Intermediate", "Questions above maximum"),
        ("Science", 3, "Expert", "Invalid difficulty"),
        ("Science", 3, "Intermediate", "Valid input"),
    ]

    for topic, num_q, diff, label in validation_cases:
        result = validate_inputs(topic, num_q, diff)
        status = "✅ PASS" if (result is None) == (label == "Valid input") else "❌ FAIL"
        print(f"   {status} | {label}: {result or 'No error'}")

    # --- Test 2: Quiz Generation (live API call) ---
    print("\n📋 Test 2: Quiz Generation (API Call)")
    test_topic = "Python Programming"
    test_num = 3
    test_diff = "Intermediate"

    print(f"   Generating {test_num} {test_diff} questions on '{test_topic}'...")

    try:
        quiz = generate_quiz(test_topic, test_num, test_diff)

        # Verify structure
        assert "quiz_title" in quiz, "Missing quiz_title"
        assert "questions" in quiz, "Missing questions"
        assert len(quiz["questions"]) == test_num, f"Expected {test_num} questions, got {len(quiz['questions'])}"

        for q in quiz["questions"]:
            assert "id" in q, "Missing question id"
            assert "text" in q, "Missing question text"
            assert "options" in q, "Missing options"
            assert len(q["options"]) == 4, "Expected 4 options"
            assert q["correct_option"] in ("A", "B", "C", "D"), "Invalid correct_option"
            assert "explanation" in q, "Missing explanation"

        print(f"   ✅ PASS | Quiz Title: {quiz['quiz_title']}")
        print(f"   ✅ PASS | Received {len(quiz['questions'])} questions with valid structure")

        # Print a preview of the first question
        q1 = quiz["questions"][0]
        print(f"\n   📝 Sample Question: {q1['text']}")
        for key, value in q1["options"].items():
            marker = " ✓" if key == q1["correct_option"] else ""
            print(f"      [{key}] {value}{marker}")
        print(f"      💡 {q1['explanation']}")

    except Exception as e:
        print(f"   ❌ FAIL | {e}")

    print("\n" + "=" * 50)
    print("🏁 Tests complete!")
    print("=" * 50)