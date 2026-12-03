# Sidharth Sajan (101338800)
# Next: Kishaan writes the first four operations and Sheethal writes group class registration.

# Member menu. To add an operation, replace not_built with your function(conn, member_id).
from menus import not_built, run_menu

OPTIONS = [
    # New people cannot log in yet, so registration may need to move to the login screen.
    # Registration saves first_name, last_name, street, city, postal_code and auth.hash_password().
    # Goal types must be 'Weight', 'Body Fat' or 'Heart Rate'.
    ("User registration", not_built),          # Kishaan
    ("Profile and fitness goals", not_built),  # Kishaan
    ("Health history", not_built),             # Kishaan
    ("PT session scheduling", not_built),      # Kishaan
    ("Group class registration", not_built),   # Sheethal
]


# Opens the member menu for the logged-in member.
def menu(conn, member_id):
    run_menu("Member", OPTIONS, conn, member_id)
