"""Register, log in and log out users with Supabase."""

import os

from dotenv import load_dotenv
from supabase import create_client

# Read the Supabase address and public key from the .env file
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


def connect():
    """A fresh connection to our Supabase project."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def register(name, email, password):
    """Create a new account. Supabase sends a confirmation email."""
    try:
        connect().auth.sign_up({"email": email, "password": password,
                                "options": {"data": {"name": name}}})
        return True, "Account created! 📧 Check your email and click the link to confirm it, then log in."
    except Exception as error:
        return False, f"Could not create the account: {error}"


def log_in(email, password):
    """Check the email and password. Returns the user's name and email if correct."""
    try:
        result = connect().auth.sign_in_with_password({"email": email, "password": password})
        name = (result.user.user_metadata or {}).get("name", email)
        return True, {"name": name, "email": result.user.email}
    except Exception as error:
        return False, f"Could not log in: {error}"