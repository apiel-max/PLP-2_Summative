"""
quiz.py — Quiz Engine
Handles everything related to running a quiz:
  - Fetching questions from the database
  - Shuffling both questions and answer options so each attempt feels fresh
  - Showing questions one by one and collecting answers
  - Giving instant feedback with the correct answer and a reason
  - Saving the score to the database
  - Retrieving score history and the leaderboard
"""

import random
from datetime import datetime
from Database import get_connection


# The three quiz topics available in the app
TOPICS = [
    "What is AI?",
    "AI Ethics & Responsibility",
    "AI in Everyday Life",
]


def fetch_questions(topic, limit=8):
    """
    Pull a random set of questions for the given topic from the database.
    Returns a list of question dictionaries, or an empty list if something goes wrong.
    """
    # Make sure the topic is one we actually support
    if topic not in TOPICS:
        print(f"\n  [ERROR] '{topic}' is not a valid topic.")
        return []

    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)

        # ORDER BY RAND() makes MySQL pick different questions each time
        cursor.execute(
            "SELECT * FROM questions WHERE topic = %s ORDER BY RAND() LIMIT %s",
            (topic, limit)
        )
        questions = cursor.fetchall()
        return questions

    except Exception as error:
        print(f"\n  [ERROR] Could not load questions: {error}\n")
        return []

    finally:
        cursor.close()
        conn.close()


def shuffle_answer_options(question):
    """
    Take a question dictionary and return a new version where the four
    answer options (A, B, C, D) have been randomly reshuffled.

    This means the correct answer will appear under a different letter
    each time the quiz is taken, so players cannot memorise positions.

    Returns:
        shuffled_question  — a copy of the question with reshuffled options
        new_correct_letter — the letter (A/B/C/D) that now holds the correct answer
    """
    # Build a list of (letter, text) pairs for the four options
    original_options = [
        ("A", question["option_a"]),
        ("B", question["option_b"]),
        ("C", question["option_c"]),
        ("D", question["option_d"]),
    ]

    # Find the text of the correct answer before we shuffle
    original_correct_letter = question["correct_answer"].upper()
    correct_answer_text = dict(original_options)[original_correct_letter]

    # Shuffle the options into a new random order
    random.shuffle(original_options)

    # Reassign letters A, B, C, D to the shuffled options
    new_labels = ["A", "B", "C", "D"]
    shuffled_question = dict(question)  # make a copy so we don't change the original

    new_correct_letter = "A"  # will be updated below

    for index, (_, option_text) in enumerate(original_options):
        new_label = new_labels[index]
        shuffled_question[f"option_{new_label.lower()}"] = option_text

        # Track which new letter now holds the correct answer
        if option_text == correct_answer_text:
            new_correct_letter = new_label

    shuffled_question["correct_answer"] = new_correct_letter
    return shuffled_question, new_correct_letter


def run_quiz(user_id, topic):
    """
    Run a full quiz session for the given user and topic.

    Steps:
      1. Fetch questions from the database
      2. Shuffle the answer options for each question
      3. Show each question and collect the player's answer
      4. Give instant feedback — correct or wrong, plus a reason
      5. Show the final score with timestamps and time taken
      6. Save the score to the database

    Returns a dictionary with the quiz results, or an empty dict if something failed.
    """
    # Basic check — user_id must be a positive integer
    if not isinstance(user_id, int) or user_id <= 0:
        print("\n  [ERROR] Invalid user session. Please log in again.\n")
        return {}

    # Get the questions from the database
    questions = fetch_questions(topic)
    if not questions:
        print(f"\n  No questions found for '{topic}'. Please try another topic.\n")
        return {}

    # Shuffle the answer options for every question so positions change each attempt
    shuffled_questions = []
    for question in questions:
        shuffled_q, _ = shuffle_answer_options(question)
        shuffled_questions.append(shuffled_q)

    score = 0
    total_questions = len(shuffled_questions)
    review_log = []  # keeps a record of every answer for the end summary
    started_at = datetime.now()

    _print_quiz_header(topic, total_questions, started_at)

    # Loop through each question one by one
    for question_number, question in enumerate(shuffled_questions, start=1):
        try:
            # Display the question and its four options
            print(f"\n  Q{question_number}. {question['question_text']}")
            print(f"       A)  {question['option_a']}")
            print(f"       B)  {question['option_b']}")
            print(f"       C)  {question['option_c']}")
            print(f"       D)  {question['option_d']}")
            print()

            # Get the player's answer
            player_answer = _get_valid_answer()
            correct_letter = question["correct_answer"].upper()
            is_correct = (player_answer == correct_letter)
            explanation = question.get("explanation", "No explanation available.")

            # Show feedback immediately after the answer
            if is_correct:
                score += 1
                print("\n  Correct!")
            else:
                # Show the full text of the correct answer so the player learns
                correct_option_text = {
                    "A": question["option_a"],
                    "B": question["option_b"],
                    "C": question["option_c"],
                    "D": question["option_d"],
                }.get(correct_letter, "")
                print(f"\n  Wrong! The correct answer was {correct_letter}) {correct_option_text}")

            # Always show the reason/explanation after each question
            print(f"  Reason: {explanation}")
            print("\n  " + "-" * 51)

            # Save this question's result for the review log
            review_log.append({
                "question":       question["question_text"],
                "your_answer":    player_answer,
                "correct_answer": correct_letter,
                "is_correct":     is_correct,
                "explanation":    explanation,
            })

        except KeyboardInterrupt:
            # Player pressed Ctrl+C — exit gracefully without saving
            print("\n\n  Quiz interrupted. Your progress will not be saved.\n")
            return {}

        except Exception as error:
            # Something unexpected went wrong with this question — skip it
            print(f"\n  [ERROR] Problem with question {question_number}: {error}. Skipping.\n")
            continue

    # Quiz is done — calculate results and save
    finished_at = datetime.now()
    percentage = round((score / total_questions) * 100, 1)

    _display_end_of_quiz(score, total_questions, percentage, started_at, finished_at)
    _save_score(user_id, topic, score, total_questions)

    return {
        "score":      score,
        "total":      total_questions,
        "percentage": percentage,
        "topic":      topic,
        "review":     review_log,
    }


def _save_score(user_id, topic, score, total):
    """Save the player's quiz result to the scores table in the database."""
    if total == 0:
        return  # Nothing to save if no questions were answered

    conn = get_connection()
    if not conn:
        print("  [WARNING] Score could not be saved — no database connection.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO scores (user_id, topic, score, total) VALUES (%s, %s, %s, %s)",
            (user_id, topic, score, total)
        )
        conn.commit()

    except Exception as error:
        print(f"  [ERROR] Could not save score: {error}")

    finally:
        cursor.close()
        conn.close()


def get_score_history(user_id):
    """
    Fetch all past quiz attempts for a given user, newest first.
    Returns a list of score records, or an empty list if none found.
    """
    if not isinstance(user_id, int) or user_id <= 0:
        return []

    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT topic, score, total, date_attempted
            FROM scores
            WHERE user_id = %s
            ORDER BY date_attempted DESC
            """,
            (user_id,)
        )
        return cursor.fetchall()

    except Exception as error:
        print(f"  [ERROR] Could not fetch history: {error}")
        return []

    finally:
        cursor.close()
        conn.close()


def get_leaderboard(limit=10):
    """
    Fetch the top players ranked by their best quiz percentage.
    Returns a list of leaderboard entries, or an empty list if none found.
    """
    # Make sure limit is a sensible number
    if not isinstance(limit, int) or limit <= 0:
        limit = 10

    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT u.username, u.age_group,
                   MAX(ROUND(s.score / s.total * 100, 1)) AS best_pct,
                   COUNT(s.id) AS attempts,
                   MAX(s.date_attempted) AS last_attempted
            FROM scores s
            JOIN users u ON s.user_id = u.id
            GROUP BY u.username, u.age_group
            ORDER BY best_pct DESC
            LIMIT %s
            """,
            (limit,)
        )
        return cursor.fetchall()

    except Exception as error:
        print(f"  [ERROR] Could not fetch leaderboard: {error}")
        return []

    finally:
        cursor.close()
        conn.close()


def _get_valid_answer():
    """
    Keep asking the player for an answer until they enter A, B, C, or D.
    Returns the valid letter as an uppercase string.
    """
    while True:
        try:
            print("  Your answer:")
            print("    A")
            print("    B")
            print("    C")
            print("    D")
            player_input = input("  Enter choice: ").strip().upper()

            if player_input in ("A", "B", "C", "D"):
                return player_input

            print("  Please enter A, B, C, or D only.")

        except EOFError:
            # Fallback in case input stream closes unexpectedly
            return "A"


def _print_quiz_header(topic, total_questions, started_at):
    """Print a clear header at the start of the quiz showing the topic and start time."""
    print("\n" + "=" * 55)
    print(f"  TOPIC: {topic.upper()}")
    print(f"  {total_questions} questions  |  Started: {started_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)


def _display_end_of_quiz(score, total_questions, percentage, started_at, finished_at):
    """
    Show the final results after the quiz ends:
    score, percentage, start time, finish time, and total time taken.
    """
    duration = finished_at - started_at
    total_seconds = int(duration.total_seconds())
    minutes, seconds = divmod(total_seconds, 60)

    print("\n" + "=" * 55)
    print("  QUIZ COMPLETE")
    print("=" * 55)
    print(f"  Your Score  :  {score} out of {total_questions}")
    print(f"  Percentage  :  {percentage}%")
    print(f"  Started     :  {started_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Finished    :  {finished_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Time Taken  :  {minutes}m {seconds}s")
    print("=" * 55 + "\n")
