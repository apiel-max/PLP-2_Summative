"""
auth.py — Authentication System
Handles user registration, login, and input validation.
Uses only basic Python — no hashing libraries or regex.
"""

from Database import get_connection


# The four age groups a user can choose from when registering
VALID_AGE_GROUPS = ["Under 13", "13-15", "16-18", "19+"]


def is_valid_username(username):
    """
    Check that the username is between 3 and 50 characters long
    and only contains letters, numbers, spaces, or underscores.
    Returns True if valid, False otherwise.
    """
    if len(username) < 3 or len(username) > 50:
        return False

    # Go through every character and make sure it is allowed
    for character in username:
        if not (character.isalpha() or character.isdigit() or character == " " or character == "_"):
            return False

    return True


def is_valid_email(email):
    """
    Check that the email address has a basic valid format.
    It must contain exactly one @ symbol and at least one dot after the @.
    Returns True if valid, False otherwise.
    """
    # Must have exactly one @ symbol
    if email.count("@") != 1:
        return False

    # Split into the part before and after the @
    local_part, domain_part = email.split("@")

    # Both parts must not be empty
    if not local_part or not domain_part:
        return False

    # The domain must contain at least one dot (e.g. gmail.com)
    if "." not in domain_part:
        return False

    # Nothing should come after the last dot (e.g. "gmail." is invalid)
    if domain_part.endswith("."):
        return False

    return True


def is_valid_password(password):
    """
    Check that the password is at least 6 characters long.
    Returns True if valid, False otherwise.
    """
    return len(password) >= 6


def register_user(username, email, password, age_group):
    """
    Register a new user in the database.
    Validates all inputs first, then checks for duplicates,
    then saves the new account.
    Returns a tuple of (success, message).
    """
    username = username.strip()
    email = email.strip()
    password = password.strip()

    # Make sure none of the fields are empty
    if not username or not email or not password:
        return False, "All fields are required."

    # Validate username format
    if not is_valid_username(username):
        return False, "Username must be 3-50 characters (letters, numbers, spaces, underscores only)."

    # Validate email format
    if not is_valid_email(email):
        return False, "Please enter a valid email address (example: name@email.com)."

    # Validate password length
    if not is_valid_password(password):
        return False, "Password must be at least 6 characters long."

    # Make sure the age group is one of the allowed options
    if age_group not in VALID_AGE_GROUPS:
        return False, "Please select a valid age group."

    # Connect to the database
    conn = get_connection()
    if not conn:
        return False, "Could not connect to the database. Please try again later."

    try:
        cursor = conn.cursor(dictionary=True)

        # Check if the username is already taken
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return False, "That username is already taken. Please choose another."

        # Check if the email is already registered
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return False, "That email is already registered. Please use another or login."

        # Save the new user — password stored as plain text
        cursor.execute(
            "INSERT INTO users (username, email, password, age_group) VALUES (%s, %s, %s, %s)",
            (username, email, password, age_group)
        )
        conn.commit()
        return True, "Account created successfully! You can now log in."

    except Exception as error:
        return False, f"Registration failed: {error}"

    finally:
        cursor.close()
        conn.close()


def login_user(username, password):
    """
    Check if the username and password match a record in the database.
    Returns a tuple of (success, message, user_id).
    user_id will be None if login fails.
    """
    username = username.strip()
    password = password.strip()

    # Make sure neither field is empty
    if not username or not password:
        return False, "Username and password cannot be empty.", None

    # Connect to the database
    conn = get_connection()
    if not conn:
        return False, "Could not connect to the database. Please try again later.", None

    try:
        cursor = conn.cursor(dictionary=True)

        # Look for a user with this exact username and password
        # BINARY ensures password comparison is case-sensitive
        cursor.execute(
            "SELECT id FROM users WHERE username = %s AND BINARY password = %s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            return True, f"Welcome back, {username}!", user["id"]

        return False, "Incorrect username or password. Please try again.", None

    except Exception as error:
        return False, f"Login error: {error}", None

    finally:
        cursor.close()
        conn.close()
