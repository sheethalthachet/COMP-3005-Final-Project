# Sidharth Sajan (101338800)
# Sidharth: demo this in the video.

# Operation 10: Equipment Maintenance (logs are never deleted).
from admin_helpers import ask_int, fetch, run_transaction
from menus import run_menu


# Lists equipment and logs.
def view(conn, admin_id):
    for row in fetch(conn, """SELECT e.equipment_id, e.name, r.name, e.status
                              FROM equipment e JOIN rooms r ON r.room_id = e.room_id
                              ORDER BY e.equipment_id"""):
        print("Equipment #%s %s in %s: %s" % row)
    print("-- maintenance logs --")
    for log, item, reported, status, admin, text in fetch(conn, """
            SELECT m.log_id, m.equipment_id, m.reported_at, m.status, a.name, m.description
            FROM maintenance_logs m JOIN admin_staff a ON a.admin_id = m.admin_id
            ORDER BY m.log_id"""):
        print(f"Log #{log} equipment #{item} {reported:%Y-%m-%d} [{status}] {admin}: {text}")


# Logs a problem and marks it Under Repair.
def log_issue(conn, admin_id):
    item = ask_int("Equipment ID")
    if item is None:
        return
    description = input("What is wrong: ").strip()
    if not description:
        print("A description is required.")
        return

    def work(cur):
        cur.execute("UPDATE equipment SET status = 'Under Repair' WHERE equipment_id = %s", (item,))
        if cur.rowcount == 0:
            raise ValueError("No equipment with that ID.")
        cur.execute("""INSERT INTO maintenance_logs (equipment_id, admin_id, description)
                       VALUES (%s, %s, %s) RETURNING log_id""", (item, admin_id, description))
        return f"Logged as maintenance log #{cur.fetchone()[0]}."

    run_transaction(conn, work)


# Assigns the repair to an admin.
def assign_repair(conn, admin_id):
    log, worker = ask_int("Log ID"), ask_int("Admin ID to assign")
    if log is None or worker is None:
        return

    def work(cur):
        cur.execute("""UPDATE maintenance_logs SET admin_id = %s, status = 'In Progress'
                       WHERE log_id = %s AND status <> 'Resolved'""", (worker, log))
        if cur.rowcount == 0:
            raise ValueError("No unresolved log with that ID.")
        return "Repair assigned. The log is now In Progress."

    run_transaction(conn, work)


# Resolves a log; Operational once nothing else is open.
def resolve(conn, admin_id):
    log = ask_int("Log ID")
    if log is None:
        return

    def work(cur):
        cur.execute("""UPDATE maintenance_logs SET status = 'Resolved', resolved_at = NOW()
                       WHERE log_id = %s AND status <> 'Resolved' RETURNING equipment_id""", (log,))
        row = cur.fetchone()
        if row is None:
            raise ValueError("No unresolved log with that ID.")
        cur.execute("""UPDATE equipment SET status = 'Operational'
                       WHERE equipment_id = %s AND NOT EXISTS (
                         SELECT 1 FROM maintenance_logs
                         WHERE equipment_id = %s AND status <> 'Resolved')""", (row[0], row[0]))
        if cur.rowcount:
            return "Resolved. The equipment is Operational again."
        return "Resolved. The equipment still has other open problems."

    run_transaction(conn, work)


# Maintenance menu.
def menu(conn, admin_id):
    run_menu("Equipment maintenance", [
        ("View equipment and logs", view),
        ("Log an issue", log_issue),
        ("Assign a repair", assign_repair),
        ("Resolve an issue", resolve),
    ], conn, admin_id, back_label="Back")
