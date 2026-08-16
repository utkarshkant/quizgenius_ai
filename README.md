# 🧠 QuizGenius AI

An AI-powered quiz generation app that creates interactive multiple-choice quizzes on any topic using Google's Gemini LLM. Built with Streamlit and the Google GenAI SDK.

## Features

- **Any Topic** — Enter any subject and get a quiz generated in seconds.
- **Configurable Difficulty** — Choose between Easy, Intermediate, and Hard.
- **Flexible Length** — Generate anywhere from 1 to 10 questions per quiz.
- **Instant Feedback** — See your score, correct answers, and AI-generated explanations after submission.
- **Clean UI** — A polished Streamlit interface with styled question cards and a detailed results review.

## Tech Stack

| Layer    | Technology                  |
|----------|-----------------------------|
| Frontend | Streamlit                   |
| Backend  | Python, Google GenAI SDK    |
| LLM      | Gemini 2.5 Flash Lite       |
| Config   | python-dotenv               |

## Prerequisites

- Python 3.10 or higher
- A Google Gemini API key — get one free at [Google AI Studio](https://aistudio.google.com/apikey)

## Setup & Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/quizgenius-ai.git
   cd quizgenius-ai
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate   # macOS / Linux
   ```

   Alternatively, you can also create a virtual environment with conda

   ```
   conda create -n <venv_name> python=3.11 -y
   conda activate <venv_name>
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Add your API key**

   Open the `.env` file and replace the placeholder with your actual key:

   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

## Usage

### Run the App

```bash
streamlit run app.py
```

This opens the app in your browser at `http://localhost:8501`. Enter a topic, pick your settings, and start quizzing!

### Test the Backend

To verify the backend logic and API connection independently:

```bash
python quiz_engine.py
```

This runs input validation tests and a live quiz generation test, printing results to the terminal.

## Project Structure

```
quizgenius-ai/
├── .env                # API key (git-ignored)
├── .gitignore          # Ignores secrets, caches, IDE files
├── requirements.txt    # Pinned Python dependencies
├── quiz_engine.py      # Backend: prompt template, validation, LLM quiz generation
├── app.py              # Frontend: Streamlit UI with setup, quiz, and results screens
└── README.md           # This file
```

## How It Works

1. The user enters a topic, number of questions, and difficulty level.
2. `quiz_engine.py` formats a structured prompt and sends it to the Gemini API with a JSON response constraint.
3. The LLM returns a JSON object containing the quiz title, questions, options, correct answers, and explanations.
4. `app.py` renders the quiz interactively, collects answers, scores them, and displays a detailed review.

## License

This project is for educational and demonstration purposes.
