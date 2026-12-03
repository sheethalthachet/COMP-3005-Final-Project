# Sidharth Sajan (101338800)
# Kishaan, Sheethal: feel free to reuse these helpers.

# Shared input checks and transactions.
from datetime import datetime
from decimal import Decimal, InvalidOperation

import psycopg2

MAX_INT = 2147483647             # INT limit
MAX_MONEY = Decimal("99999999.99")  # money limit


# Asks for a positive whole number (None if invalid).
def ask_int(label):
    text = input(f"{label}: ").strip()
    try:
        value = int(text)
    except ValueError:
        value = 0
    if 0 < value <= MAX_INT:
        return value
    print("Please enter a positive whole number.")
    return None


# Asks for a date and time (None if invalid).
def ask_time(label):
    text = input(f"{label} (YYYY-MM-DD HH:MM): ").strip()
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Wrong date format.")
        return None


# Asks for a positive dollar amount.
def ask_money(label):
    try:
        value = Decimal(input(f"{label}: ").strip())
        if value.is_finite() and 0 < value <= MAX_MONEY and value == value.quantize(Decimal("0.01")):
            return value
    except InvalidOperation:
        pass
    print("Enter an amount above 0 with at most 2 decimals.")
    return None


# Picks from a numbered list.
def ask_choice(label, choices):
    for number, choice in enumerate(choices, 1):
        print(f"  {number} {choice}")
    text = input(f"{label}: ").strip()
    for number, choice in enumerate(choices, 1):
        if text == str(number):
            return choice
    print("Invalid choice.")
    return None


# Saves all changes, or none if something fails.
def run_transaction(conn, work):
    try:
        with conn.cursor() as cur:
            message = work(cur)
        conn.commit()
        print(message)
    except ValueError as error:  # our own checks
        conn.rollback()
        print("Error:", error)
    except psycopg2.Error as error:  # database rules and trigger
        conn.rollback()
        print("Error:", error.diag.message_primary or error)


# Runs a read-only query.
def fetch(conn, query, params=()):
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()
    finally:
        conn.rollback()
