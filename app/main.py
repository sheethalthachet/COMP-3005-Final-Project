# Sidharth Sajan (101338800)
# Kishaan, Sheethal: please add your code in member.py and trainer.py.

# App start: connect, log in, open the menu.
import getpass

import psycopg2

import admin
import member
import registration
import trainer
from auth import verify_password
from db import connect

# Role name, login query and menu for each choice.
ROLES = {
    "1": ("Member", "SELECT member_id, first_name || ' ' || last_name, password_hash "
                    "FROM members WHERE email = %s", member),
    "2": ("Trainer", "SELECT trainer_id, name, password_hash FROM trainers WHERE email = %s", trainer),
    "3": ("Admin", "SELECT admin_id, name, password_hash FROM admin_staff WHERE email = %s", admin),
}


# Returns (id, name) if the login is correct.
def find_user(conn, query, email, password):
    try:
        with conn.cursor() as cur:
            cur.execute(query, (email,))  # prevents SQL injection
            row = cur.fetchone()
    finally:
        conn.rollback()  # end the read
    if row is None or not verify_password(password, row[2]):
        return None
    return row[0], row[1]


# Login screen loop.
def login_loop(conn):
    while True:
        print("\n=== Health & Fitness Club ===")
        choice = input("1 Member, 2 Trainer, 3 Admin, 4 Register, 0 Exit: ").strip()
        if choice == "0":
            return
        if choice == "4":
            # Kishaan: new members sign up here (operation 1), since they can't log in yet.
            registration.register(conn)
            continue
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
            menu_module.menu(conn, user[0])  # open role menu
        except psycopg2.Error as error:
            # show errors without crashing
            if conn.closed:
                print("Lost the database connection.")
                return
            conn.rollback()  # undo the failed action
            print("Database error:", error)


# Runs the app and always closes the connection.
def main():
    conn = connect()
    try:
        login_loop(conn)
    except (KeyboardInterrupt, EOFError):
        print()  # Ctrl+C
    finally:
        conn.close()
        print("Goodbye.")


if __name__ == "__main__":
    main()
