# Kishaan Gidda
# Operation 1: User Registration (opened from the login screen in main.py).
import getpass
from datetime import date, datetime

import psycopg2

from admin_helpers import run_transaction
from auth import hash_password
from member_helpers import ask_text, check_email_format, check_email_free


def ask_birth_date():
    text = input("Date of birth (YYYY-MM-DD): ").strip()
    try:
        born = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Use the date format YYYY-MM-DD.") from None
    if born >= date.today():
        raise ValueError("Date of birth must be in the past.")
    if born.year < 1900:
        raise ValueError("Date of birth is too far in the past.")
    return born


def ask_new_password():
    password = getpass.getpass("Password (hidden as you type): ")
    if not password.strip():
        raise ValueError("Password cannot be empty.")
    if getpass.getpass("Confirm password: ") != password:
        raise ValueError("Passwords do not match.")
    return password


def ask_registration():
    details = {
        "first": ask_text("First name", 50, required=True),
        "last": ask_text("Last name", 50, required=True),
        "born": ask_birth_date(),
        "gender": ask_text("Gender (optional)", 20),
        "email": ask_text("Email", 120, required=True),
    }
    check_email_format(details["email"])
    details["password"] = ask_new_password()
    details["phone"] = ask_text("Phone (optional)", 20)
    details["street"] = ask_text("Street (optional)", 100)
    details["city"] = ask_text("City (optional)", 50)
    details["postal"] = ask_text("Postal code (optional)", 10)
    return details


def register(conn):
    print("\n--- New member registration ---")
    try:
        details = ask_registration()
    except ValueError as error:
        print("Error:", error)
        return
    details["hash"] = hash_password(details.pop("password"))  # never store the real password

    def work(cur):
        check_email_free(cur, details["email"])
        try:
            cur.execute("""INSERT INTO members (first_name, last_name, date_of_birth, gender, email,
                                                password_hash, phone, street, city, postal_code)
                           VALUES (%(first)s, %(last)s, %(born)s, %(gender)s, %(email)s,
                                   %(hash)s, %(phone)s, %(street)s, %(city)s, %(postal)s)
                           RETURNING member_id""", details)
        except psycopg2.errors.UniqueViolation:
            raise ValueError("That email is already registered.") from None
        new_id = cur.fetchone()[0]
        return f"Registered. Your member ID is {new_id}. Log in as a Member with your email."

    run_transaction(conn, work)
