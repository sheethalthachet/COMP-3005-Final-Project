# Sidharth Sajan (101338800)
# Next: Kishaan and Sheethal fill in member.py and trainer.py; no changes needed here for that.

# Starts the app: connects to the database, logs the user in, opens their menu.
import psycopg2

import admin
import member
import trainer
from db import connect

# For each menu choice: role name, query to find the user, and that role's menu file.
ROLES = {
    "1": ("Member", "SELECT member_id, name FROM members WHERE member_id = %s", member),
    "2": ("Trainer", "SELECT trainer_id, name FROM trainers WHERE trainer_id = %s", trainer),
    "3": ("Admin", "SELECT admin_id, name FROM admin_staff WHERE admin_id = %s", admin),
}
MAX_ID = 2147483647  # biggest number an ID column can hold


# Turns the typed text into an ID, or returns None if it is not valid.
def parse_id(text):
    try:
        value = int(text.strip())
    except ValueError:
        return None
    return value if 0 < value <= MAX_ID else None


# Looks up the user by ID. Returns None if nobody has that ID.
def find_user(conn, query, user_id):
    try:
        with conn.cursor() as cur:
            cur.execute(query, (user_id,))  # ID is passed separately to block SQL injection
            return cur.fetchone()
    finally:
        conn.rollback()  # end the read so nothing is left open


# Keeps showing the login screen until the user picks Exit.
def login_loop(conn):
    while True:
        print("\n=== Health & Fitness Club ===")
        choice = input("1 Member, 2 Trainer, 3 Admin, 0 Exit: ").strip()
        if choice == "0":
            return
        if choice not in ROLES:
            print("Invalid choice.")
            continue
        role, query, menu_module = ROLES[choice]
        user_id = parse_id(input("Enter your ID: "))
        if user_id is None:
            print("The ID must be a positive whole number.")
            continue
        try:
            user = find_user(conn, query, user_id)
            if user is None:
                print("No user with that ID.")
                continue
            print(f"\nWelcome, {user[1]} ({role})")
            menu_module.menu(conn, user[0])  # open the menu for this role
        except psycopg2.Error as error:
            # show database errors without crashing
            if conn.closed:
                print("Lost the database connection.")
                return
            conn.rollback()  # undo the failed action
            print("Database error:", error)


# Opens the connection, runs the app, and always closes the connection at the end.
def main():
    conn = connect()
    try:
        login_loop(conn)
    except (KeyboardInterrupt, EOFError):
        print()  # user pressed Ctrl+C
    finally:
        conn.close()
        print("Goodbye.")


if __name__ == "__main__":
    main()
