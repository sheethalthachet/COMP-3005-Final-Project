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
    class_str = input("Class ID: ").strip()
    if not class_str.isdigit():
        print("Class ID must be a number.")
        return
    class_id = int(class_str)

    with conn.cursor() as cur:
        #Locking the class row so two members can't take the last spot at once
        cur.execute(
            "SELECT capacity FROM group_classes "
            "WHERE class_id = %s AND status = 'Scheduled' FOR UPDATE",
            (class_id,),
        )
        row = cur.fetchone()
        if row is None:
            conn.rollback()
            print("Class not found or cancelled.")
            return
        capacity = row[0]

        #Counting current enrollments against the capacity
        cur.execute("SELECT COUNT(*) FROM class_enrollments WHERE class_id = %s", (class_id,))
        if cur.fetchone()[0] >= capacity:
            conn.rollback()
            print("Class is full.")
            return

        #Rejecting a second enrollment in the same class
        cur.execute(
            "SELECT 1 FROM class_enrollments WHERE member_id = %s AND class_id = %s",
            (member_id, class_id),
        )
        if cur.fetchone():
            conn.rollback()
            print("Already registered.")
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
