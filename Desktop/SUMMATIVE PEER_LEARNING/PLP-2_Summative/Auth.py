"""
main.py — Entry Point
Ties all modules together and controls the full application flow.
Matches the interface described in the group's project document:

  Welcome Screen → Main Menu (Register | Login | Exit)
       ↓
  Quiz Menu → Topic 1 | Topic 2 | Topic 3 | View My Scores | Logout
"""

from database import setup_database
from auth import register_user, login_user
from quiz import run_quiz, get_score_history, get_leaderboard, TOPICS
from utils import (
    print_welcome, print_main_menu_header, loading_animation,
    display_result, display_history, display_leaderboard,
    display_wrong_answers, get_menu_choice, prompt_input,
    age_group_menu, clear_screen
)


def main():
    # ── Step 1: Initialise Database ───────────────────────────────────────────
    setup_database()

    # ── Step 2: Welcome Screen ────────────────────────────────────────────────
    # "prompts the user whether they want to proceed (Y or N)"
    if not print_welcome():
        print("\n  Thank you for visiting. Goodbye! 👋\n")
        return

    # ── Step 3: Main Menu Loop ────────────────────────────────────────────────
    while True:
        print_main_menu_header()

        choice = get_menu_choice(["Register", "Login", "Exit"], "Enter your choice")

        if choice == "Exit":
            print("\n  Thank you for using the AI Literacy Quiz App. Goodbye! 👋\n")
            break

        elif choice == "Register":
            _handle_register()

        elif choice == "Login":
            user_id, username = _handle_login()
            if user_id:
                _quiz_menu(user_id, username)


# ── Registration Flow ─────────────────────────────────────────────────────────

def _handle_register():
    clear_screen()
    print("\n  ── CREATE AN ACCOUNT ──\n")

    username  = prompt_input("Choose a username")
    password  = prompt_input("Choose a password (min. 6 characters)", hidden=True)
    age_group = age_group_menu()

    success, msg = register_user(username, password, age_group)
    print(f"\n  {'✅' if success else '❌'}  {msg}\n")
    input("  Press Enter to return to the main menu...")


# ── Login Flow ────────────────────────────────────────────────────────────────

def _handle_login():
    """
    Prompt for credentials and return (user_id, username) on success,
    or (None, None) on failure.
    """
    clear_screen()
    print("\n  ── LOGIN ──\n")

    username = prompt_input("Username")
    password = prompt_input("Password", hidden=True)

    success, msg, user_id = login_user(username, password)
    print(f"\n  {'✅' if success else '❌'}  {msg}\n")

    if success:
        loading_animation("Loading your profile")
        return user_id, username

    input("  Press Enter to return to the main menu...")
    return None, None


# ── Quiz Menu (post-login) ────────────────────────────────────────────────────

def _quiz_menu(user_id: int, username: str):
    """
    The Quiz Menu shown after a successful login.
    Matches Interface Requirements Section 3 exactly:
      1. What is AI?
      2. AI Ethics & Responsibility
      3. AI in Everyday Life
      4. View my previous scores
      5. Logout
    """
    while True:
        clear_screen()
        print(f"\n  Logged in as: {username}\n")
        print("  Select a topic you want to take a quiz on:\n")

        menu_options = TOPICS + ["View my previous scores", "Leaderboard", "Logout"]
        choice = get_menu_choice(menu_options, "Enter your choice")

        if choice == "Logout":
            print(f"\n  Logged out. See you next time, {username}! 👋\n")
            input("  Press Enter to return to the main menu...")
            break

        elif choice == "View my previous scores":
            history = get_score_history(user_id)
            display_history(history)
            input("  Press Enter to continue...")

        elif choice == "Leaderboard":
            board = get_leaderboard()
            display_leaderboard(board)
            input("  Press Enter to continue...")

        else:
            # choice is one of the three quiz topics
            _run_quiz_flow(user_id, topic=choice)


def _run_quiz_flow(user_id: int, topic: str):
    """Run a quiz on the selected topic, display results, and offer review."""
    result = run_quiz(user_id, topic)

    if not result:
        input("  Press Enter to continue...")
        return

    display_result(result)

    # Offer review of wrong answers
    review_choice = get_menu_choice(
        ["Review wrong answers", "Return to quiz menu"],
        "What would you like to do?"
    )
    if review_choice == "Review wrong answers":
        display_wrong_answers(result["review"])

    input("  Press Enter to continue...")


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()