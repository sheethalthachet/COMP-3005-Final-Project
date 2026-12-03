# Sidharth Sajan (101338800)
# Kishaan: please add your four operations. Sheethal: please add class registration.

# Replace not_built with your function(conn, member_id).
from menus import not_built, run_menu

OPTIONS = [
    # Kishaan: you may need to move registration to the login screen.
    # Save name and address as separate columns, and hash the password.
    # Goal types: 'Weight', 'Body Fat', 'Heart Rate'.
    ("User registration", not_built),          # Kishaan
    ("Profile and fitness goals", not_built),  # Kishaan
    ("Health history", not_built),             # Kishaan
    ("PT session scheduling", not_built),      # Kishaan
    ("Group class registration", not_built),   # Sheethal
]


# Opens the member menu.
def menu(conn, member_id):
    run_menu("Member", OPTIONS, conn, member_id)
