# Sidharth Sajan (101338800)
# Kishaan, Sheethal: please use run_menu for your menus.

# Shared menu code.


# Placeholder for unfinished operations.
def not_built(conn, user_id):
    print("This operation is not implemented yet.")


# Shows a menu until the user picks 0.
def run_menu(title, options, conn, user_id, back_label="Log out"):
    while True:
        print(f"\n--- {title} menu ---")
        for number, (label, _) in enumerate(options, 1):
            print(f"{number} {label}")
        print(f"0 {back_label}")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        for number, (_, action) in enumerate(options, 1):
            if choice == str(number):
                action(conn, user_id)  # run choice
                break
        else:
            print("Invalid choice.")  # no match
