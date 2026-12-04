# Sidharth Sajan (101338800)
# Sheethal Thachet (101332602)

# Replace not_built with function(conn, trainer_id).
#from menus import not_built, run_menu
from datetime import datetime
from menus import run_menu

# Operation 5: Set Availability. (Sheethal)
# #Adding one time slot for the logged-in trainer. Rejecting it if it overlaps a slot the trainer already has, so one trainer's slots never overlap
def set_availability(conn, trainer_id):
    #Asking for the start and end of the slot as text
    start_str = input("Start (YYYY-MM-DD HH:MM): ").strip()
    end_str = input("End (YYYY-MM-DD HH:MM): ").strip()

    #Converting the text to datetime values (Bad input stops here)
    try:
        start = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
        end = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Use the format YYYY-MM-DD HH:MM.")
        return

    #Slot ends after it starts
    if end <= start:
        print("End must be after start.")
        return

    with conn.cursor() as cur:
        #Checking ofr overlaping
        cur.execute(
            "SELECT COUNT(*) FROM trainer_availability "
            "WHERE trainer_id = %s AND start_time < %s AND end_time > %s",
            (trainer_id, end, start),
        )
        if cur.fetchone()[0] > 0:
            #Undoing anything this transaction started, then reporting the conflict
            conn.rollback()
            print("That overlaps an existing availability slot.")
            return

        #No overlaping, so saving the new slot
        cur.execute(
            "INSERT INTO trainer_availability (trainer_id, start_time, end_time) "
            "VALUES (%s, %s, %s)",
            (trainer_id, start, end),
        )
    #saveing the change to the database
    conn.commit()
    print("Availability added.")

# Operation 6: Schedule View. (sheethal)
#Showing the logged-in trainer's upcoming PT sessions and group classes, and reading from the v_trainer_schedule view
def schedule_view(conn, trainer_id):
    with conn.cursor() as cur:
        #Geting only this trainer's rows that haven't ended yet (earliest first)
        cur.execute(
            "SELECT kind, start_time, end_time, room_id FROM v_trainer_schedule "
            "WHERE trainer_id = %s AND end_time > NOW() ORDER BY start_time",
            (trainer_id,),
        )
        #Pulling every matching row into memory before the cursor closes
        rows = cur.fetchall()

    #Nothing scheduled, so saying so and stoping
    if not rows:
        print("No upcoming sessions or classes.")
        return

    #Printing each session or class on its own line (the "kind" column says whether it is a PT Session or a Group Class)
    for kind, start, end, room_id in rows:
        print(f"{kind}: {start} to {end} (room {room_id})")

# Operation 7: Member Lookup (Sheethal)
#Letting the logged-in trainer search for their own clients by name (Read only: this function never changes member data)
def member_lookup(conn, trainer_id):
    #Asking for a name (Partial names work, such as "sar" for "Sarah")
    search = input("Member name (partial is fine): ").strip()

    with conn.cursor() as cur:
        cur.execute(
            """
            -- Select the member, their full name, their active fitness goal,
            -- and their most recent health metric.
            SELECT m.member_id,
                   m.first_name || ' ' || m.last_name,
                   g.goal_type, g.target_value,
                   h.weight_kg, h.recorded_at
            FROM members m
            -- Each member's Active goal. LEFT JOIN keeps members with no goal.
            LEFT JOIN fitness_goals g
                   ON g.member_id = m.member_id AND g.status = 'Active'
            -- Only the newest health metric for each member.
            -- LATERAL lets this subquery use m.member_id from the outer query.
            LEFT JOIN LATERAL (
                SELECT weight_kg, recorded_at FROM health_metrics
                WHERE member_id = m.member_id
                ORDER BY recorded_at DESC LIMIT 1
            ) h ON TRUE
            -- Only members who have a booked PT session with this trainer.
            -- This keeps the trainer to their own clients.
            WHERE EXISTS (SELECT 1 FROM pt_sessions s
                          WHERE s.member_id = m.member_id
                            AND s.trainer_id = %s AND s.status = 'Booked')
              -- Case-insensitive partial match on the full name.
              AND LOWER(m.first_name || ' ' || m.last_name) LIKE LOWER(%s)
            """,
            #The % signs make the search match anywhere in the name
            (trainer_id, f"%{search}%"),
        )
        rows = cur.fetchall()

    #No clients matched, so saying so and stopping
    if not rows:
        print("No matching clients found.")
        return

    #Printing one line per match: ID, name, goal, and latest weight with its date
    for member_id, name, goal_type, target, weight, when in rows:
        print(f"{member_id} {name} | goal: {goal_type} {target} | " f"last weight: {weight} kg on {when}")

OPTIONS = [
    ("Set availability", set_availability),  #Sheethal
    ("Schedule view", schedule_view),     #Sheethal
    ("Member lookup", member_lookup),     #Sheethal
]


# Opens the trainer menu.
def menu(conn, trainer_id):
    run_menu("Trainer", OPTIONS, conn, trainer_id)
