# Sidharth Sajan (101338800)
# Next: Sheethal writes all three trainer operations.

# Trainer menu. To add an operation, replace not_built with your function(conn, trainer_id).
from menus import not_built, run_menu

OPTIONS = [
    ("Set availability", not_built),  # Sheethal
    ("Schedule view", not_built),     # Sheethal
    ("Member lookup", not_built),     # Sheethal
]


# Opens the trainer menu for the logged-in trainer.
def menu(conn, trainer_id):
    run_menu("Trainer", OPTIONS, conn, trainer_id)
