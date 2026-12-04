# Kishaan Gidda
# Operation 2: Profile Management and Fitness Goals.
from decimal import Decimal

from admin_helpers import ask_choice, fetch, run_transaction
from member_helpers import ask_number, ask_text, check_email_format, check_email_free, show
from menus import run_menu

GOAL_TYPES = ["Weight", "Body Fat", "Heart Rate"]
GOAL_LIMITS = {"Weight": Decimal("500"), "Body Fat": Decimal("100"), "Heart Rate": Decimal("300")}

LATEST_METRICS = """
    SELECT (SELECT weight_kg FROM health_metrics WHERE member_id = %(member)s
              AND weight_kg IS NOT NULL ORDER BY recorded_at DESC LIMIT 1),
           (SELECT body_fat_pct FROM health_metrics WHERE member_id = %(member)s
              AND body_fat_pct IS NOT NULL ORDER BY recorded_at DESC LIMIT 1),
           (SELECT heart_rate FROM health_metrics WHERE member_id = %(member)s
              AND heart_rate IS NOT NULL ORDER BY recorded_at DESC LIMIT 1)"""

# Profile fields a member can edit: (column, label, max length).
DETAIL_FIELDS = [
    ("first_name", "First name", 50),
    ("last_name", "Last name", 50),
    ("gender", "Gender", 20),
    ("phone", "Phone", 20),
    ("street", "Street", 100),
    ("city", "City", 50),
    ("postal_code", "Postal code", 10),
]


def load_profile(conn, member_id):
    rows = fetch(conn, """SELECT first_name, last_name, gender, phone, street, city, postal_code,
                                 email, date_of_birth, registered_on
                          FROM members WHERE member_id = %s""", (member_id,))
    return rows[0] if rows else None


def view_profile(conn, member_id):
    row = load_profile(conn, member_id)
    if row is None:
        print("Member not found.")
        return
    first, last, gender, phone, street, city, postal, email, born, joined = row
    print(f"#{member_id} {first} {last} | born {born} | gender {show(gender)}")
    print(f"Email {email} | phone {show(phone)}")
    print(f"Address: {show(street)}, {show(city)} {show(postal)}")
    print(f"Member since {joined}")


def update_details(conn, member_id):
    current = load_profile(conn, member_id)
    if current is None:
        print("Member not found.")
        return
    print("Press Enter to keep the current value.")
    try:
        changes = {column: ask_text(f"{label} [{show(current[i])}]", size)
                   for i, (column, label, size) in enumerate(DETAIL_FIELDS)}
        changes["email"] = ask_text(f"Email [{current[7]}]", 120)
        if changes["email"]:
            check_email_format(changes["email"])
    except ValueError as error:
        print("Error:", error)
        return
    if not any(changes.values()):
        print("Nothing changed.")
        return
    changes["member"] = member_id

    def work(cur):
        if changes["email"]:
            check_email_free(cur, changes["email"], member_id)
        # COALESCE keeps the old value wherever the member left the field blank.
        cur.execute("""UPDATE members SET
                         first_name = COALESCE(%(first_name)s, first_name),
                         last_name = COALESCE(%(last_name)s, last_name),
                         gender = COALESCE(%(gender)s, gender),
                         phone = COALESCE(%(phone)s, phone),
                         street = COALESCE(%(street)s, street),
                         city = COALESCE(%(city)s, city),
                         postal_code = COALESCE(%(postal_code)s, postal_code),
                         email = COALESCE(%(email)s, email)
                       WHERE member_id = %(member)s""", changes)
        return "Profile updated."

    run_transaction(conn, work)


def view_goals(conn, member_id):
    goals = fetch(conn, """SELECT goal_id, goal_type, target_value, status, set_on
                           FROM fitness_goals WHERE member_id = %s
                           ORDER BY status = 'Active' DESC, set_on DESC, goal_id DESC""",
                  (member_id,))
    if not goals:
        print("You have no fitness goals yet.")
        return
    # newest weight, body fat and heart rate, in the same order as GOAL_TYPES
    latest = dict(zip(GOAL_TYPES, fetch(conn, LATEST_METRICS, {"member": member_id})[0]))
    for goal_id, goal_type, target, status, set_on in goals:
        line = f"Goal #{goal_id} {goal_type} target {target} [{status}, set {set_on}]"
        value = latest[goal_type]
        if status == "Active":
            line += (f" | latest {value}, {abs(value - target)} from target"
                     if value is not None else " | no measurement yet")
        print(line)


def set_goal(conn, member_id):
    goal_type = ask_choice("Goal type", GOAL_TYPES)
    if goal_type is None:
        return
    try:
        target = ask_number("Target value", GOAL_LIMITS[goal_type])
    except ValueError as error:
        print("Error:", error)
        return
    if target is None:
        print("A target value is required.")
        return

    def work(cur):
        # Replace first, only one Active goal per type is allowed by the unique index.
        cur.execute("""UPDATE fitness_goals SET status = 'Replaced'
                       WHERE member_id = %s AND goal_type = %s AND status = 'Active'
                       RETURNING goal_id""", (member_id, goal_type))
        old = cur.fetchone()
        cur.execute("""INSERT INTO fitness_goals (member_id, goal_type, target_value, status)
                       VALUES (%s, %s, %s, 'Active') RETURNING goal_id""",
                    (member_id, goal_type, target))
        message = f"New {goal_type} goal #{cur.fetchone()[0]} set to {target}."
        return message + (f" Old goal #{old[0]} is now Replaced." if old else "")

    run_transaction(conn, work)


def menu(conn, member_id):
    run_menu("Profile and fitness goals", [
        ("View profile", view_profile),
        ("Update personal details", update_details),
        ("View goals and progress", view_goals),
        ("Set a new goal", set_goal),
    ], conn, member_id, back_label="Back")
