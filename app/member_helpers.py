# Kishaan Gidda
# Shared input checks for the member operations (raise ValueError on bad input).
import re
from decimal import Decimal, InvalidOperation

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def ask_text(label, max_len, required=False):
    text = input(f"{label}: ").strip()
    if required and not text:
        raise ValueError(f"{label} is required.")
    if len(text) > max_len:
        raise ValueError(f"{label} must be at most {max_len} characters.")
    return text or None


def ask_number(label, high, whole=False):
    text = input(f"{label}: ").strip()
    if not text:
        return None
    try:
        value = int(text) if whole else Decimal(text)
    except (ValueError, InvalidOperation):
        raise ValueError(f"{label} must be a number.") from None
    if not whole and not value.is_finite():
        raise ValueError(f"{label} must be a number.")
    if not 0 < value <= high:
        raise ValueError(f"{label} must be above 0 and at most {high}.")
    return value


def check_email_format(email):
    if len(email) > 120 or not EMAIL_PATTERN.match(email):
        raise ValueError("That email is not valid (example: name@example.com).")


def check_email_free(cur, email, member_id=-1):
    cur.execute("SELECT 1 FROM members WHERE LOWER(email) = LOWER(%s) AND member_id <> %s",
                (email, member_id))
    if cur.fetchone():
        raise ValueError("That email is already registered.")


def show(value):
    return "-" if value is None else value
