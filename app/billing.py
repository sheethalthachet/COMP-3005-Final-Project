# Sidharth Sajan (101338800)
# Kishaan: please keep member IDs 1-3 for my sample invoices.

# Operation 12: Billing and Payment (simulated).
from admin_helpers import ask_choice, ask_int, ask_money, fetch, run_transaction
from menus import run_menu

ITEM_TYPES = ["Membership", "PT Session", "Class"]
METHODS = ["Card", "Cash", "Bank Transfer"]

# Totals are calculated, not stored.
INVOICES = """
SELECT i.invoice_id, m.first_name || ' ' || m.last_name, i.due_on,
       COALESCE((SELECT SUM(amount) FROM invoice_items x WHERE x.invoice_id = i.invoice_id), 0),
       COALESCE((SELECT SUM(amount) FROM payments p WHERE p.invoice_id = i.invoice_id), 0)
FROM invoices i JOIN members m ON m.member_id = i.member_id
"""


# Gets the invoice status.
def status_of(total, paid):
    if paid >= total:
        return "Paid"
    return "Partially Paid" if paid > 0 else "Unpaid"


# Asks for one line item (None if invalid).
def ask_item():
    description = input("Item description: ").strip()
    if not description:
        print("A description is required.")
        return None
    item_type = ask_choice("Item type", ITEM_TYPES)
    if item_type is None:
        return None
    amount = ask_money("Amount")
    if amount is None:
        return None
    return description, item_type, amount


# Adds an item with the next line number.
def add_line(cur, invoice_id, item):
    cur.execute("""INSERT INTO invoice_items (invoice_id, line_no, description, item_type, amount)
                   SELECT %s, COALESCE(MAX(line_no), 0) + 1, %s, %s, %s
                   FROM invoice_items WHERE invoice_id = %s""", (invoice_id, *item, invoice_id))


# Locks the invoice while changing it.
def lock_invoice(cur, invoice_id):
    cur.execute("SELECT 1 FROM invoices WHERE invoice_id = %s FOR UPDATE", (invoice_id,))
    if cur.fetchone() is None:
        raise ValueError("No invoice with that ID.")


# Lists all invoices.
def view_all(conn, admin_id):
    rows = fetch(conn, INVOICES + " ORDER BY i.invoice_id")
    if not rows:
        print("There are no invoices yet.")
    for ident, name, due, total, paid in rows:
        print(f"Invoice #{ident} {name}: total {total}, paid {paid}, due {due} "
              f"[{status_of(total, paid)}]")


# Shows one invoice in detail.
def view_one(conn, admin_id):
    invoice = ask_int("Invoice ID")
    if invoice is None:
        return
    rows = fetch(conn, INVOICES + " WHERE i.invoice_id = %s", (invoice,))
    if not rows:
        print("No invoice with that ID.")
        return
    _, name, due, total, paid = rows[0]
    print(f"Invoice #{invoice} for {name}, due {due}")
    for item in fetch(conn, """SELECT line_no, description, item_type, amount FROM invoice_items
                               WHERE invoice_id = %s ORDER BY line_no""", (invoice,)):
        print("  %s. %s (%s) %s" % item)
    for amount, method, when in fetch(conn, """SELECT amount, method, paid_on FROM payments
                                      WHERE invoice_id = %s ORDER BY paid_on""", (invoice,)):
        print(f"  payment {amount} by {method} on {when:%Y-%m-%d}")
    print(f"Total {total}, paid {paid}, owing {total - paid} [{status_of(total, paid)}]")


# Creates an invoice with its items.
def generate(conn, admin_id):
    member = ask_int("Member ID")
    if member is None:
        return
    items = []
    while True:
        item = ask_item()
        if item:
            items.append(item)
        if input("Add another item? (y/n): ").strip().lower() != "y":
            break
    if not items:
        print("No invoice made: it needs at least one item.")
        return

    def work(cur):
        cur.execute("SELECT 1 FROM members WHERE member_id = %s", (member,))
        if cur.fetchone() is None:
            raise ValueError("No member with that ID.")
        cur.execute("""INSERT INTO invoices (member_id, due_on)
                       VALUES (%s, CURRENT_DATE + 30) RETURNING invoice_id""", (member,))
        invoice = cur.fetchone()[0]
        for item in items:
            add_line(cur, invoice, item)
        return f"Created invoice #{invoice}, total {sum(item[2] for item in items)} [Unpaid]."

    run_transaction(conn, work)


# Adds an item to an invoice.
def add_item(conn, admin_id):
    invoice = ask_int("Invoice ID")
    if invoice is None:
        return
    item = ask_item()
    if item is None:
        return

    def work(cur):
        lock_invoice(cur, invoice)
        add_line(cur, invoice, item)
        return "Item added."

    run_transaction(conn, work)


# Records a payment, up to the amount owed.
def pay(conn, admin_id):
    invoice = ask_int("Invoice ID")
    if invoice is None:
        return
    amount = ask_money("Amount")
    if amount is None:
        return
    method = ask_choice("Method", METHODS)
    if method is None:
        return

    def work(cur):
        lock_invoice(cur, invoice)
        cur.execute(INVOICES + " WHERE i.invoice_id = %s", (invoice,))
        _, _, _, total, paid = cur.fetchone()
        if amount > total - paid:
            raise ValueError(f"Payment is too large. Only {total - paid} is owed.")
        cur.execute("INSERT INTO payments (invoice_id, amount, method) VALUES (%s, %s, %s)",
                    (invoice, amount, method))
        return f"Payment recorded. Invoice is now {status_of(total, paid + amount)}."

    run_transaction(conn, work)


# Billing menu.
def menu(conn, admin_id):
    run_menu("Billing and payment", [
        ("View all invoices", view_all),
        ("View one invoice", view_one),
        ("Generate an invoice", generate),
        ("Add an item to an invoice", add_item),
        ("Record a payment", pay),
    ], conn, admin_id, back_label="Back")
