"""
QuizGenius AI - Streamlit Frontend (Simplified)
A clean, minimal version focused on readability and understanding the app flow.
"""

import streamlit as st
from quiz_engine import generate_quiz, VALID_DIFFICULTIES, MIN_QUESTIONS, MAX_QUESTIONS

# ─── Page Config ───
st.set_page_config(page_title="QuizGenius AI", page_icon="🧠", layout="centered")


# ─── Session State Initialization ───
# Streamlit reruns the entire script on every interaction (button click, input change).
# Session state lets us persist data across these reruns.
def init_session_state():
    defaults = {
        "quiz_data": None,       # Stores the generated quiz JSON
        "user_answers": {},      # Maps question index -> selected option (A/B/C/D)
        "submitted": False,      # Whether the user has submitted answers
        "current_step": "setup", # Tracks which screen to show: setup | quiz | results
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_quiz():
    """Clear all quiz state and go back to the setup screen."""
    st.session_state.quiz_data = None
    st.session_state.user_answers = {}
    st.session_state.submitted = False
    st.session_state.current_step = "setup"


# ─── Screen 1: Setup ───
def render_setup_form():
    """Show the quiz configuration form where users pick topic, difficulty, and question count."""

    st.header("⚙️ Configure Your Quiz")

    # st.form groups inputs together so the app only reruns once (on submit), not on every keystroke
    with st.form("quiz_setup_form"):
        topic = st.text_input(
            "📚 Topic",
            placeholder="e.g. Python Programming, World War II, Space Exploration...",
        )

        col1, col2 = st.columns(2)
        with col1:
            num_questions = st.slider(
                "🔢 Number of Questions",
                min_value=MIN_QUESTIONS,
                max_value=MAX_QUESTIONS,
                value=3,
            )
        with col2:
            difficulty = st.selectbox(
                "🎯 Difficulty",
                options=VALID_DIFFICULTIES,
                index=1,
            )

        submitted = st.form_submit_button("🚀 Generate Quiz", use_container_width=True)

    # This block runs only when the form is submitted
    if submitted:
        if not topic.strip():
            st.error("Please enter a topic to generate a quiz.")
            return

        with st.spinner("🧠 Generating your quiz... This may take a few seconds."):
            try:
                quiz_data = generate_quiz(topic, num_questions, difficulty)
                st.session_state.quiz_data = quiz_data
                st.session_state.user_answers = {}
                st.session_state.submitted = False
                st.session_state.current_step = "quiz"
                st.rerun()  # Rerun the script so render_quiz() takes over
            except (ValueError, RuntimeError) as e:
                st.error(f"Failed to generate quiz: {e}")


# ─── Screen 2: Quiz ───
def render_quiz():
    """Display quiz questions with radio buttons for answering."""
    quiz = st.session_state.quiz_data

    st.header(f"✨ {quiz['quiz_title']}")
    st.caption(f"{len(quiz['questions'])} questions • Select your answers and submit")
    st.divider()

    with st.form("quiz_answer_form"):
        for i, q in enumerate(quiz["questions"]):
            # Question text
            st.subheader(f"Q{q['id']}. {q['text']}")

            # Build readable option labels like "A. Option text"
            option_labels = [f"{key}. {value}" for key, value in q["options"].items()]

            choice = st.radio(
                f"Select your answer for Q{q['id']}",
                options=option_labels,
                index=None,          # No default selection
                key=f"q_{i}",
                label_visibility="collapsed",  # Hide the label since the subheader is enough
            )

            # Extract just the letter (A/B/C/D) from "A. Option text"
            if choice:
                st.session_state.user_answers[i] = choice[0]

            st.divider()

        # Action buttons
        col1, col2 = st.columns([3, 1])
        with col1:
            submit_btn = st.form_submit_button("📝 Submit Answers", use_container_width=True)
        with col2:
            back_btn = st.form_submit_button("↩️ Back")

    if back_btn:
        reset_quiz()
        st.rerun()

    if submit_btn:
        total = len(quiz["questions"])
        answered = len(st.session_state.user_answers)

        if answered < total:
            st.warning(f"You've answered {answered}/{total} questions. Please answer all before submitting.")
        else:
            st.session_state.submitted = True
            st.session_state.current_step = "results"
            st.rerun()


# ─── Screen 3: Results ───
def render_results():
    """Show the final score and detailed feedback for each question."""
    quiz = st.session_state.quiz_data
    answers = st.session_state.user_answers
    questions = quiz["questions"]
    total = len(questions)

    # Calculate score
    score = sum(
        1 for i, q in enumerate(questions)
        if answers.get(i) == q["correct_option"]
    )

    # Score summary
    percentage = int((score / total) * 100)
    if percentage == 100:
        emoji, message = "🏆", "Perfect Score! You're a master!"
    elif percentage >= 70:
        emoji, message = "🌟", "Great job! You know your stuff!"
    elif percentage >= 40:
        emoji, message = "💪", "Good effort! Keep studying!"
    else:
        emoji, message = "📖", "Keep learning, you'll get there!"

    st.header(f"{emoji} Score: {score}/{total}")
    st.subheader(f"{percentage}% correct — {message}")
    st.divider()

    # Detailed review of each question
    st.header("📋 Detailed Review")

    for i, q in enumerate(questions):
        user_ans = answers.get(i, "—")
        is_correct = user_ans == q["correct_option"]

        st.subheader(f"Q{q['id']}. {q['text']}")

        # Show each option with markers for correct/wrong
        for key, value in q["options"].items():
            if key == q["correct_option"]:
                st.markdown(f"✅ **{key}. {value}**")
            elif key == user_ans and not is_correct:
                st.markdown(f"❌ ~~{key}. {value}~~")
            else:
                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{key}. {value}")

        # Feedback
        if is_correct:
            st.success("✓ Correct!")
        else:
            st.error(f"✗ Wrong — Correct answer: {q['correct_option']}")

        st.info(f"💡 {q['explanation']}")
        st.divider()

    # Restart
    if st.button("🔄 Take Another Quiz", use_container_width=True):
        reset_quiz()
        st.rerun()


# ─── Main App ───
def main():
    init_session_state()

    # Header
    st.title("🧠 QuizGenius AI")
    st.caption("Generate AI-powered quizzes on any topic in seconds")
    st.divider()

    # Route to the correct screen based on current step
    if st.session_state.current_step == "setup":
        render_setup_form()
    elif st.session_state.current_step == "quiz":
        render_quiz()
    elif st.session_state.current_step == "results":
        render_results()

    # Footer
    st.divider()
    st.caption("Built with ❤️ using Streamlit & Google Gemini AI")


if __name__ == "__main__":
    main()
