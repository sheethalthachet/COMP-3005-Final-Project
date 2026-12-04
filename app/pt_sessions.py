# Kishaan Gidda
# Operation 4: PT Session Scheduling (book, reschedule, cancel).
from datetime import datetime

from admin_helpers import ask_int, ask_time, fetch, run_transaction
from member_helpers import show
from menus import run_menu
from room_booking import check_room_size

# Conflict checks. Two times overlap when start_time < end AND end_time > start.
SLOT_CHECKS = [
    ("""SELECT 1 FROM pt_sessions WHERE trainer_id = %(trainer)s AND status = 'Booked'
        AND start_time < %(end)s AND end_time > %(start)s AND session_id <> %(own)s""",
     "The trainer already has a PT session at that time."),
    ("""SELECT 1 FROM group_classes WHERE trainer_id = %(trainer)s AND status = 'Scheduled'
        AND start_time < %(end)s AND end_time > %(start)s""",
     "The trainer is teaching a class at that time."),
    ("""SELECT 1 FROM pt_sessions WHERE member_id = %(member)s AND status = 'Booked'
        AND start_time < %(end)s AND end_time > %(start)s AND session_id <> %(own)s""",
     "You already have a PT session at that time."),
    ("""SELECT 1 FROM class_enrollments e JOIN group_classes g ON g.class_id = e.class_id
        WHERE e.member_id = %(member)s AND g.status = 'Scheduled'
        AND g.start_time < %(end)s AND g.end_time > %(start)s""",
     "You are enrolled in a class at that time."),
    ("""SELECT 1 FROM pt_sessions WHERE room_id = %(room)s AND status = 'Booked'
        AND start_time < %(end)s AND end_time > %(start)s AND session_id <> %(own)s
        UNION ALL
        SELECT 1 FROM group_classes WHERE room_id = %(room)s AND status = 'Scheduled'
        AND start_time < %(end)s AND end_time > %(start)s""",
     "That room is already booked at that time."),
]


def check_slot(cur, member_id, trainer, room, start, end, own=-1):
    if end <= start:
        raise ValueError("The end time must be after the start time.")
    if start <= datetime.now():
        raise ValueError("The session must start in the future.")
    # lock the trainer so two members cannot grab the same slot at once
    cur.execute("SELECT 1 FROM trainers WHERE trainer_id = %s FOR UPDATE", (trainer,))
    if cur.fetchone() is None:
        raise ValueError("No trainer with that ID.")
    check_room_size(cur, room, 1)
    cur.execute("""SELECT 1 FROM trainer_availability
                   WHERE trainer_id = %s AND start_time <= %s AND end_time >= %s""",
                (trainer, start, end))
    if cur.fetchone() is None:
        raise ValueError("The trainer is not available at that time.")
    # own is the session being rescheduled (-1 for a new booking), so it does not clash with itself
    params = {"member": member_id, "trainer": trainer, "room": room,
              "start": start, "end": end, "own": own}
    for query, message in SLOT_CHECKS:
        cur.execute(query, params)
        if cur.fetchone():
            raise ValueError(message)


def view_sessions(conn, member_id):
    rows = fetch(conn, """SELECT s.session_id, t.name, r.name, s.start_time, s.end_time, s.status
                          FROM pt_sessions s
                          JOIN trainers t ON t.trainer_id = s.trainer_id
                          JOIN rooms r ON r.room_id = s.room_id
                          WHERE s.member_id = %s ORDER BY s.start_time""", (member_id,))
    if not rows:
        print("You have no PT sessions.")
    for ident, trainer, room, start, end, status in rows:
        print(f"Session #{ident}: {start:%Y-%m-%d %H:%M} to {end:%H:%M} with {trainer} "
              f"in {room} [{status}]")


def show_booking_options(conn):
    print("-- trainer availability --")
    for ident, name, specialty, start, end in fetch(conn, """
            SELECT t.trainer_id, t.name, t.specialty, a.start_time, a.end_time
            FROM trainer_availability a JOIN trainers t ON t.trainer_id = a.trainer_id
            WHERE a.end_time > NOW() ORDER BY a.start_time"""):
        print(f"Trainer #{ident} {name} ({show(specialty)}): {start:%Y-%m-%d %H:%M} to {end:%H:%M}")
    print("-- rooms --")
    for row in fetch(conn, "SELECT room_id, name, room_type FROM rooms ORDER BY room_id"):
        print("Room #%s %s (%s)" % row)


def ask_period(prefix=""):
    start = ask_time(f"{prefix}Start")
    if start is None:
        return None
    end = ask_time(f"{prefix}End")
    return None if end is None else (start, end)


def book_session(conn, member_id):
    show_booking_options(conn)
    trainer = ask_int("Trainer ID")
    if trainer is None:
        return
    room = ask_int("Room ID")
    if room is None:
        return
    period = ask_period()
    if period is None:
        return

    def work(cur):
        check_slot(cur, member_id, trainer, room, *period)
        cur.execute("""INSERT INTO pt_sessions (member_id, trainer_id, room_id, start_time, end_time)
                       VALUES (%s, %s, %s, %s, %s) RETURNING session_id""",
                    (member_id, trainer, room, *period))
        return f"Session #{cur.fetchone()[0]} booked."

    run_transaction(conn, work)


def own_upcoming_session(cur, member_id, session):
    cur.execute("""SELECT trainer_id, room_id FROM pt_sessions
                   WHERE session_id = %s AND member_id = %s AND status = 'Booked'
                   AND start_time > NOW() FOR UPDATE""", (session, member_id))
    row = cur.fetchone()
    if row is None:
        raise ValueError("You have no upcoming booked session with that ID.")
    return row


def reschedule_session(conn, member_id):
    session = ask_int("Session ID to reschedule")
    if session is None:
        return
    period = ask_period("New ")
    if period is None:
        return

    def work(cur):
        trainer, room = own_upcoming_session(cur, member_id, session)
        check_slot(cur, member_id, trainer, room, *period, own=session)
        cur.execute("UPDATE pt_sessions SET start_time = %s, end_time = %s WHERE session_id = %s",
                    (*period, session))
        return f"Session #{session} moved to {period[0]:%Y-%m-%d %H:%M}."

    run_transaction(conn, work)


def cancel_session(conn, member_id):
    session = ask_int("Session ID to cancel")
    if session is None:
        return

    def work(cur):
        own_upcoming_session(cur, member_id, session)
        cur.execute("UPDATE pt_sessions SET status = 'Cancelled' WHERE session_id = %s", (session,))
        return f"Session #{session} cancelled."

    run_transaction(conn, work)


def menu(conn, member_id):
    run_menu("PT session scheduling", [
        ("View my sessions", view_sessions),
        ("Book a session", book_session),
        ("Reschedule a session", reschedule_session),
        ("Cancel a session", cancel_session),
    ], conn, member_id, back_label="Back")
