# Sidharth Sajan (101338800)
# Sheethal: please enroll members into the classes made here.

# Operation 11: Class Management.
from datetime import datetime

from admin_helpers import ask_int, ask_time, fetch, run_transaction
from menus import run_menu
from room_booking import check_room_size


# Asks for class details (None if invalid).
def ask_details():
    values = []
    for question in ("Trainer ID", "Room ID", "Capacity"):
        values.append(ask_int(question))
        if values[-1] is None:
            return None
    for question in ("Start", "End"):
        values.append(ask_time(question))
        if values[-1] is None:
            return None
    return values


# Checks time, room size and trainer (class_id -1 = new).
def check_class(cur, trainer, room, capacity, start, end, class_id):
    if end <= start:
        raise ValueError("The end time must be after the start time.")
    if start <= datetime.now():
        raise ValueError("The class must start in the future.")
    check_room_size(cur, room, capacity)
    cur.execute("SELECT 1 FROM trainers WHERE trainer_id = %s FOR UPDATE", (trainer,))
    if cur.fetchone() is None:
        raise ValueError("No trainer with that ID.")
    cur.execute("""SELECT 1 FROM trainer_availability
                   WHERE trainer_id = %s AND start_time <= %s AND end_time >= %s""",
                (trainer, start, end))
    if cur.fetchone() is None:
        raise ValueError("The trainer is not available at that time.")
    cur.execute("""SELECT 1 FROM pt_sessions WHERE trainer_id = %s AND status = 'Booked'
                   AND start_time < %s AND end_time > %s""", (trainer, end, start))
    if cur.fetchone():
        raise ValueError("The trainer has a PT session at that time.")
    cur.execute("""SELECT 1 FROM group_classes WHERE trainer_id = %s AND status = 'Scheduled'
                   AND start_time < %s AND end_time > %s AND class_id <> %s""",
                (trainer, end, start, class_id))
    if cur.fetchone():
        raise ValueError("The trainer is teaching another class at that time.")


# Stops double-booking enrolled members.
def check_members_free(cur, class_id, start, end):
    cur.execute("""
        SELECT 1 FROM class_enrollments mine
        WHERE mine.class_id = %s AND (
          EXISTS (SELECT 1 FROM pt_sessions s WHERE s.member_id = mine.member_id
                  AND s.status = 'Booked' AND s.start_time < %s AND s.end_time > %s)
          OR EXISTS (SELECT 1 FROM class_enrollments other
                     JOIN group_classes g ON g.class_id = other.class_id
                     WHERE other.member_id = mine.member_id AND g.class_id <> mine.class_id
                     AND g.status = 'Scheduled' AND g.start_time < %s AND g.end_time > %s))""",
                (class_id, end, start, end, start))
    if cur.fetchone():
        raise ValueError("An enrolled member already has a booking at that time.")


# Lists classes.
def view(conn, admin_id):
    rows = fetch(conn, """
        SELECT g.class_id, g.title, t.name, g.room_id, g.start_time, g.end_time,
               (SELECT COUNT(*) FROM class_enrollments e WHERE e.class_id = g.class_id),
               g.capacity, g.status
        FROM group_classes g JOIN trainers t ON t.trainer_id = g.trainer_id
        ORDER BY g.start_time""")
    if not rows:
        print("There are no classes yet.")
    for ident, title, trainer, room, start, end, taken, capacity, status in rows:
        print(f"Class #{ident} {title}: {trainer}, room {room}, "
              f"{start:%Y-%m-%d %H:%M} to {end:%H:%M}, {taken}/{capacity} enrolled [{status}]")


# Creates a class.
def create(conn, admin_id):
    title = input("Title: ").strip()
    if not title:
        print("A title is required.")
        return
    details = ask_details()
    if details is None:
        return
    trainer, room, capacity, start, end = details

    def work(cur):
        check_class(cur, trainer, room, capacity, start, end, -1)
        cur.execute("""INSERT INTO group_classes
                       (title, trainer_id, room_id, start_time, end_time, capacity)
                       VALUES (%s, %s, %s, %s, %s, %s) RETURNING class_id""",
                    (title, trainer, room, start, end, capacity))
        return f"Created class #{cur.fetchone()[0]}."

    run_transaction(conn, work)


# Updates a class.
def update(conn, admin_id):
    class_id = ask_int("Class ID to update")
    if class_id is None:
        return
    details = ask_details()
    if details is None:
        return
    trainer, room, capacity, start, end = details

    def work(cur):
        # block enrolling during the update
        cur.execute("SELECT 1 FROM group_classes WHERE class_id = %s AND status = 'Scheduled' "
                    "FOR UPDATE", (class_id,))
        if cur.fetchone() is None:
            raise ValueError("No scheduled class with that ID.")
        cur.execute("SELECT COUNT(*) FROM class_enrollments WHERE class_id = %s", (class_id,))
        enrolled = cur.fetchone()[0]
        if capacity < enrolled:
            raise ValueError(f"{enrolled} members are already enrolled, so capacity is too low.")
        check_class(cur, trainer, room, capacity, start, end, class_id)
        check_members_free(cur, class_id, start, end)
        cur.execute("""UPDATE group_classes SET trainer_id = %s, room_id = %s, capacity = %s,
                       start_time = %s, end_time = %s WHERE class_id = %s""",
                    (trainer, room, capacity, start, end, class_id))
        return "Class updated."

    run_transaction(conn, work)


# Cancels a class and lists who to notify.
def cancel(conn, admin_id):
    class_id = ask_int("Class ID to cancel")
    if class_id is None:
        return

    def work(cur):
        cur.execute("""UPDATE group_classes SET status = 'Cancelled'
                       WHERE class_id = %s AND status = 'Scheduled'""", (class_id,))
        if cur.rowcount == 0:
            raise ValueError("No scheduled class with that ID.")
        cur.execute("""SELECT m.first_name, m.last_name, m.email FROM class_enrollments e
                       JOIN members m ON m.member_id = e.member_id
                       WHERE e.class_id = %s ORDER BY m.member_id""", (class_id,))
        people = ["  %s %s <%s>" % row for row in cur.fetchall()]
        return "\n".join(["Class cancelled. Members to notify:"] + (people or ["  (none)"]))

    run_transaction(conn, work)


# Class management menu.
def menu(conn, admin_id):
    run_menu("Class management", [
        ("View classes", view),
        ("Create a class", create),
        ("Update a class", update),
        ("Cancel a class", cancel),
    ], conn, admin_id, back_label="Back")
