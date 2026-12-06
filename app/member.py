# Sidharth Sajan (101338800)
# Kishaan Gidda: operations 1 to 4 live in registration.py, member_profile.py, health.py
# and pt_sessions.py. Sheethal Thachet: operation 8 (group class registration) is below.

# Member menu.
import health
import member_profile
import pt_sessions
from menus import run_menu


#operation 8: Group Class Registration (sheethal)
#enrollign the logged-in member in a group class if it has space
def group_class_registration(conn, member_id):
    raw = input("Class ID: ").strip()
    try:
        class_id = int(raw)
    except ValueError:
        print("Class ID must be a whole number.")
        return

    with conn.cursor() as cur:
        cur.execute(
            "SELECT capacity, start_time, end_time FROM group_classes "
            "WHERE class_id = %s AND status = 'Scheduled' FOR UPDATE",
            (class_id,),
        )
        row = cur.fetchone()
        if row is None:
            conn.rollback()
            print("Class not found or cancelled.")
            return
        capacity, start, end = row

        cur.execute(
            "SELECT 1 FROM class_enrollments WHERE member_id = %s AND class_id = %s",
            (member_id, class_id),
        )
        if cur.fetchone():
            conn.rollback()
            print("Already registered.")
            return

        cur.execute(
            "SELECT COUNT(*) FROM class_enrollments WHERE class_id = %s",
            (class_id,),
        )
        if cur.fetchone()[0] >= capacity:
            conn.rollback()
            print("Class is full.")
            return

        #Blocking the booking if the member has an overlapping class or PT session
        cur.execute(
            """
            SELECT 1 FROM class_enrollments ce
            JOIN group_classes gc ON gc.class_id = ce.class_id
            WHERE ce.member_id = %s AND gc.status = 'Scheduled'
              AND gc.start_time < %s AND gc.end_time > %s
            UNION ALL
            SELECT 1 FROM pt_sessions
            WHERE member_id = %s AND status = 'Booked'
              AND start_time < %s AND end_time > %s
            """,
            (member_id, end, start, member_id, end, start),
        )
        if cur.fetchone():
            conn.rollback()
            print("You already have a class or PT session at that time.")
            return

        cur.execute(
            "INSERT INTO class_enrollments (member_id, class_id) VALUES (%s, %s)", 
            (member_id, class_id),
        )
    conn.commit()
    print("Registered.")

# User registration (operation 1) is on the login screen, in main.py.
OPTIONS = [
    ("Profile and fitness goals", member_profile.menu),  # Kishaan
    ("Health history", health.menu),                     # Kishaan
    ("PT session scheduling", pt_sessions.menu),         # Kishaan
    ("Group class registration", group_class_registration),   # Sheethal
]


# Opens the member menu.
def menu(conn, member_id):
    run_menu("Member", OPTIONS, conn, member_id)
