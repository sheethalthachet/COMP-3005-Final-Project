# Sidharth Sajan (101338800)
# Kishaan: please save PT bookings in pt_sessions so they show up here.

# Operation 9: Room Booking.
from admin_helpers import ask_int, fetch, run_transaction
from menus import run_menu

# All active room bookings.
BOOKINGS = """
SELECT 'PT session' AS kind, session_id AS id, room_id, start_time, end_time
  FROM pt_sessions WHERE status = 'Booked'
UNION ALL
SELECT 'Class', class_id, room_id, start_time, end_time
  FROM group_classes WHERE status = 'Scheduled'
"""


# Checks the room exists and is big enough.
def check_room_size(cur, room_id, people):
    cur.execute("SELECT capacity FROM rooms WHERE room_id = %s", (room_id,))
    row = cur.fetchone()
    if row is None:
        raise ValueError("No room with that ID.")
    if people > row[0]:
        raise ValueError(f"That room only holds {row[0]} people, but {people} are needed.")


# Lists rooms and bookings.
def list_bookings(conn, admin_id):
    for room in fetch(conn, "SELECT room_id, name, room_type, capacity FROM rooms ORDER BY room_id"):
        print("Room #%s %s (%s, holds %s)" % room)
    print("-- bookings --")
    for kind, ident, room, start, end in fetch(conn, BOOKINGS + " ORDER BY start_time"):
        print(f"{kind} #{ident}: room {room}, {start:%Y-%m-%d %H:%M} to {end:%H:%M}")


# Shows one room's schedule.
def room_schedule(conn, admin_id):
    room = ask_int("Room ID")
    if room is None:
        return
    rows = fetch(conn, "SELECT kind, id, start_time, end_time FROM (" + BOOKINGS +
                 ") AS b WHERE room_id = %s ORDER BY start_time", (room,))
    if not rows:
        print("Nothing is booked in that room (or it does not exist).")
    for kind, ident, start, end in rows:
        print(f"{start:%Y-%m-%d %H:%M} to {end:%H:%M}  {kind} #{ident}")


# Assigns a PT session room (trigger blocks clashes).
def assign_to_session(conn, admin_id):
    session, room = ask_int("PT session ID"), ask_int("Room ID")
    if session is None or room is None:
        return

    def work(cur):
        check_room_size(cur, room, 1)
        cur.execute("UPDATE pt_sessions SET room_id = %s WHERE session_id = %s AND status = 'Booked'",
                    (room, session))
        if cur.rowcount == 0:
            raise ValueError("No booked PT session with that ID.")
        return "Room assigned to the PT session."

    run_transaction(conn, work)


# Assigns a class room.
def assign_to_class(conn, admin_id):
    class_id, room = ask_int("Class ID"), ask_int("Room ID")
    if class_id is None or room is None:
        return

    def work(cur):
        cur.execute("SELECT capacity FROM group_classes WHERE class_id = %s AND status = 'Scheduled' "
                    "FOR UPDATE", (class_id,))
        row = cur.fetchone()
        if row is None:
            raise ValueError("No scheduled class with that ID.")
        check_room_size(cur, room, row[0])
        cur.execute("UPDATE group_classes SET room_id = %s WHERE class_id = %s", (room, class_id))
        return "Room assigned to the class."

    run_transaction(conn, work)


# Room booking menu.
def menu(conn, admin_id):
    run_menu("Room booking", [
        ("View rooms and bookings", list_bookings),
        ("View one room's schedule", room_schedule),
        ("Assign room to a PT session", assign_to_session),
        ("Assign room to a class", assign_to_class),
    ], conn, admin_id, back_label="Back")
