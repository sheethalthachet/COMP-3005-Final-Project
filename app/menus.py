# Sidharth Sajan (101338800)
# Next: Kishaan and Sheethal use run_menu through their role files; no edits needed here.

# Menu code shared by all three roles.


# Placeholder for operations that are not written yet.
def not_built(conn, user_id):
    print("This operation is not implemented yet.")


# Shows a numbered menu and runs the chosen function until the user logs out.
def run_menu(title, options, conn, user_id):
    while True:
        print(f"\n--- {title} menu ---")
        for number, (label, _) in enumerate(options, 1):
            print(f"{number} {label}")
        print("0 Log out")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        for number, (_, action) in enumerate(options, 1):
            if choice == str(number):
                action(conn, user_id)  # run the picked operation
                break
        else:
            print("Invalid choice.")  # nothing matched
