# Sidharth Sajan (101338800)
# Next: Sidharth writes the four admin operations below.

# Admin menu. To add an operation, replace not_built with a function(conn, admin_id).
from menus import not_built, run_menu

OPTIONS = [
    ("Room booking", not_built),
    ("Equipment maintenance", not_built),
    ("Class management", not_built),
    ("Billing and payment", not_built),
]


# Opens the admin menu for the logged-in admin.
def menu(conn, admin_id):
    run_menu("Admin", OPTIONS, conn, admin_id)
