# Sidharth Sajan (101338800)
# Kishaan: please add your four operations. Sheethal: please add class registration.

# Replace not_built with your function(conn, member_id).
from menus import not_built, run_menu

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

OPTIONS = [
    # Kishaan: you may need to move registration to the login screen.
    # Save name and address as separate columns, and hash the password.
    # Goal types: 'Weight', 'Body Fat', 'Heart Rate'.
    ("User registration", not_built),          # Kishaan
    ("Profile and fitness goals", not_built),  # Kishaan
    ("Health history", not_built),             # Kishaan
    ("PT session scheduling", not_built),      # Kishaan
    ("Group class registration", group_class_registration),   # Sheethal
]


# Opens the member menu.
def menu(conn, member_id):
    run_menu("Member", OPTIONS, conn, member_id)
