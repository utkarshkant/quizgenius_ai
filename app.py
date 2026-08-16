"""
QuizGenius AI - Streamlit Frontend
Interactive quiz application powered by Google's Gemini LLM.
"""

import streamlit as st
from quiz_engine import generate_quiz, VALID_DIFFICULTIES, MIN_QUESTIONS, MAX_QUESTIONS

# ─── Page Config ───
st.set_page_config(
    page_title="QuizGenius AI",
    page_icon="🧠",
    layout="centered",
)

# ─── Custom Styling ───
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@400;500;600&display=swap');

    /* Global */
    .stApp {
        font-family: 'DM Sans', sans-serif;
    }

    /* Hero header */
    .hero {
        text-align: center;
        padding: 2rem 0 1rem;
    }
    .hero h1 {
        font-family: 'DM Serif Display', serif;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    .hero p {
        font-size: 1.1rem;
        opacity: 0.7;
    }

    /* Question card */
    .question-card {
        background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(168,85,247,0.08));
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.5rem;
    }
    .question-card h3 {
        font-family: 'DM Serif Display', serif;
        font-size: 1.2rem;
        margin-bottom: 0.8rem;
    }

    /* Result badges */
    .correct-badge {
        background: linear-gradient(135deg, #059669, #10b981);
        color: white;
        padding: 0.6rem 1.2rem;
        border-radius: 10px;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.5rem;
    }
    .wrong-badge {
        background: linear-gradient(135deg, #dc2626, #ef4444);
        color: white;
        padding: 0.6rem 1.2rem;
        border-radius: 10px;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.5rem;
    }

    /* Score card */
    .score-card {
        text-align: center;
        background: linear-gradient(135deg, rgba(99,102,241,0.12), rgba(236,72,153,0.12));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 20px;
        padding: 2.5rem;
        margin: 2rem 0;
    }
    .score-card .score-number {
        font-family: 'DM Serif Display', serif;
        font-size: 3.5rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    .score-card .score-label {
        font-size: 1.1rem;
        opacity: 0.7;
    }

    /* Divider */
    .custom-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(99,102,241,0.3), transparent);
        border: none;
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ─── Session State Initialization ───
def init_session_state():
    """
    Initialize Streamlit session state with default values for quiz tracking.
    
    Sets up the foundational state variables that persist across page reruns:
    - quiz_data: Holds the generated quiz questions and metadata
    - user_answers: Stores user's selected answers by question index
    - submitted: Tracks whether user has submitted their answers
    - current_step: Controls which UI screen to display (setup/quiz/results)
    
    Only initializes keys that don't already exist, preserving existing state
    after page reruns to maintain application flow.
    """
    defaults = {
        "quiz_data": None,
        "user_answers": {},
        "submitted": False,
        "current_step": "setup",  # setup | quiz | results
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_quiz():
    """
    Reset all quiz state variables to their initial values.
    
    Clears completed quiz data and returns the user to the setup form.
    Used when user clicks "Back" during quiz or "Take Another Quiz" after results.
    
    This allows users to start a fresh quiz without clearing other session data.
    """
    st.session_state.quiz_data = None
    st.session_state.user_answers = {}
    st.session_state.submitted = False
    st.session_state.current_step = "setup"


# ─── UI Components ───
def render_header():
    st.markdown("""
        <div class="hero">
            <h1>🧠 QuizGenius AI</h1>
            <p>Generate AI-powered quizzes on any topic in seconds</p>
        </div>
        <div class="custom-divider"></div>
    """, unsafe_allow_html=True)


def render_setup_form():
    """Render the quiz configuration form."""

    st.markdown("### ⚙️ Configure Your Quiz")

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
                index=1,  # default to Intermediate
            )

        submitted = st.form_submit_button(
            "🚀 Generate Quiz",
            use_container_width=True,
        )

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
                st.rerun()
            except (ValueError, RuntimeError) as e:
                st.error(f"Failed to generate quiz: {e}")


def render_quiz():
    """Render quiz questions with radio buttons."""
    quiz = st.session_state.quiz_data

    # Quiz title
    st.markdown(f"### ✨ {quiz['quiz_title']}")
    st.caption(f"{len(quiz['questions'])} questions • Select your answers and submit")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Render each question
    with st.form("quiz_answer_form"):
        for i, q in enumerate(quiz["questions"]):
            st.markdown(
                f'<div class="question-card"><h3>Q{q["id"]}. {q["text"]}</h3></div>',
                unsafe_allow_html=True,
            )

            # Build option labels: "A. Option text"
            option_labels = [f"{key}. {value}" for key, value in q["options"].items()]

            choice = st.radio(
                f"Select your answer for Q{q['id']}",
                options=option_labels,
                index=None,
                key=f"q_{i}",
                label_visibility="collapsed",
            )

            # Store just the letter (A/B/C/D) if answered
            if choice:
                st.session_state.user_answers[i] = choice[0]

            st.markdown("---")

        col1, col2 = st.columns([3, 1])
        with col1:
            submit_btn = st.form_submit_button(
                "📝 Submit Answers",
                use_container_width=True,
            )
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


def render_results():
    """Show score and detailed feedback."""
    quiz = st.session_state.quiz_data
    answers = st.session_state.user_answers
    questions = quiz["questions"]
    total = len(questions)

    # Calculate score
    score = sum(
        1 for i, q in enumerate(questions)
        if answers.get(i) == q["correct_option"]
    )

    # Score card
    percentage = int((score / total) * 100)
    if percentage == 100:
        emoji, message = "🏆", "Perfect Score! You're a master!"
    elif percentage >= 70:
        emoji, message = "🌟", "Great job! You know your stuff!"
    elif percentage >= 40:
        emoji, message = "💪", "Good effort! Keep studying!"
    else:
        emoji, message = "📖", "Keep learning, you'll get there!"

    st.markdown(f"""
        <div class="score-card">
            <div style="font-size: 2.5rem;">{emoji}</div>
            <div class="score-number">{score}/{total}</div>
            <div class="score-label">{percentage}% correct • {message}</div>
        </div>
    """, unsafe_allow_html=True)

    # Detailed review
    st.markdown("### 📋 Detailed Review")
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    for i, q in enumerate(questions):
        user_ans = answers.get(i, "—")
        is_correct = user_ans == q["correct_option"]

        st.markdown(
            f'<div class="question-card"><h3>Q{q["id"]}. {q["text"]}</h3></div>',
            unsafe_allow_html=True,
        )

        # Show all options with visual markers
        for key, value in q["options"].items():
            if key == q["correct_option"]:
                st.markdown(f"✅ **{key}. {value}**")
            elif key == user_ans and not is_correct:
                st.markdown(f"❌ ~~{key}. {value}~~")
            else:
                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{key}. {value}")

        # Result badge
        if is_correct:
            st.markdown('<div class="correct-badge">✓ Correct</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="wrong-badge">✗ Wrong — Correct answer: {q["correct_option"]}</div>',
                unsafe_allow_html=True,
            )

        # Explanation
        st.info(f"💡 {q['explanation']}")
        st.markdown("---")

    # Restart button
    if st.button("🔄 Take Another Quiz", use_container_width=True):
        reset_quiz()
        st.rerun()


# ─── Main App ───
def main():
    init_session_state()
    render_header()

    if st.session_state.current_step == "setup":
        render_setup_form()

    elif st.session_state.current_step == "quiz":
        render_quiz()

    elif st.session_state.current_step == "results":
        render_results()

    # Footer
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.caption("Built with ❤️ using Streamlit & Google Gemini AI")


if __name__ == "__main__":
    main()