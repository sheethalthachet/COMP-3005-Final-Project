# Sidharth Sajan (101338800)
# Sidharth: demo these four operations in the video.

# Admin menu (operations 9-12).
import billing
import class_management
import equipment
import room_booking
from menus import run_menu

OPTIONS = [
    ("Room booking", room_booking.menu),
    ("Equipment maintenance", equipment.menu),
    ("Class management", class_management.menu),
    ("Billing and payment", billing.menu),
]


# Opens the admin menu.
def menu(conn, admin_id):
    run_menu("Admin", OPTIONS, conn, admin_id)
