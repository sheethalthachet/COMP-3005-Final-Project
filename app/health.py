# Kishaan Gidda
# Operation 3: Health History (rows are only ever added, never changed).
from decimal import Decimal

from admin_helpers import fetch, run_transaction
from member_helpers import ask_number, show
from menus import run_menu

# Health metric columns: (column, label, highest allowed value, whole number?).
METRICS = [
    ("height_cm", "Height (cm)", Decimal("300"), False),
    ("weight_kg", "Weight (kg)", Decimal("500"), False),
    ("body_fat_pct", "Body fat (%)", Decimal("100"), False),
    ("heart_rate", "Resting heart rate (bpm)", 300, True),
]


def log_metric(conn, member_id):
    print("Press Enter to skip a measurement.")
    try:
        values = {column: ask_number(label, high, whole) for column, label, high, whole in METRICS}
    except ValueError as error:
        print("Error:", error)
        return
    if all(value is None for value in values.values()):
        print("Enter at least one measurement.")
        return
    values["member"] = member_id

    def work(cur):
        cur.execute("""INSERT INTO health_metrics
                         (member_id, recorded_at, height_cm, weight_kg, body_fat_pct, heart_rate)
                       VALUES (%(member)s, NOW(), %(height_cm)s, %(weight_kg)s,
                               %(body_fat_pct)s, %(heart_rate)s)
                       RETURNING recorded_at""", values)
        return f"Saved at {cur.fetchone()[0]:%Y-%m-%d %H:%M:%S}."

    run_transaction(conn, work)


def view_history(conn, member_id):
    rows = fetch(conn, """SELECT recorded_at, height_cm, weight_kg, body_fat_pct, heart_rate
                          FROM health_metrics WHERE member_id = %s
                          ORDER BY recorded_at DESC""", (member_id,))
    if not rows:
        print("No health metrics recorded yet.")
    for when, height, weight, fat, heart in rows:
        print(f"{when:%Y-%m-%d %H:%M}  height {show(height)} cm, weight {show(weight)} kg, "
              f"body fat {show(fat)}%, heart rate {show(heart)} bpm")


def menu(conn, member_id):
    run_menu("Health history", [
        ("Log new metrics", log_metric),
        ("View history", view_history),
    ], conn, member_id, back_label="Back")
