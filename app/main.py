# Sidharth Sajan (101338800)
# Next: Kishaan and Sheethal fill in member.py and trainer.py; no changes needed here for that.

# Starts the app: connects to the database, logs the user in, opens their menu.
import getpass

import psycopg2

import admin
import member
import trainer
from auth import verify_password
from db import connect

# For each menu choice: role name, query to find the user, and that role's menu file.
ROLES = {
    "1": ("Member", "SELECT member_id, first_name || ' ' || last_name, password_hash "
                    "FROM members WHERE email = %s", member),
    "2": ("Trainer", "SELECT trainer_id, name, password_hash FROM trainers WHERE email = %s", trainer),
    "3": ("Admin", "SELECT admin_id, name, password_hash FROM admin_staff WHERE email = %s", admin),
}


# Returns (id, name) if the email and password match, otherwise None.
def find_user(conn, query, email, password):
    try:
        with conn.cursor() as cur:
            cur.execute(query, (email,))  # email is passed separately to block SQL injection
            row = cur.fetchone()
    finally:
        conn.rollback()  # end the read so nothing is left open
    if row is None or not verify_password(password, row[2]):
        return None
    return row[0], row[1]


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
        email = input("Email: ").strip()
        password = getpass.getpass("Password (hidden as you type): ")
        try:
            user = find_user(conn, query, email, password)
            if user is None:
                print("Wrong email or password.")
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
