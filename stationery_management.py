
import json
import os
from datetime import datetime

# ─────────────────────────────────────────────
#  Data Storage (JSON file-based persistence)
# ─────────────────────────────────────────────
DATA_FILE = "stationery_data.json"
LOW_STOCK_THRESHOLD = 5  # default threshold


def load_data():
    """Load inventory and history from JSON file."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"inventory": {}, "history": []}


def save_data(data):
    """Save inventory and history to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ─────────────────────────────────────────────
#  Validation Helpers
# ─────────────────────────────────────────────

def validate_item_name(name):
    """Validate item name: non-empty string."""
    if not name or not name.strip():
        raise ValueError("Item name cannot be empty.")
    return name.strip().title()


def validate_quantity(qty_str):
    """Validate quantity: must be a non-negative integer."""
    try:
        qty = int(qty_str)
        if qty < 0:
            raise ValueError
        return qty
    except ValueError:
        raise ValueError("Quantity must be a non-negative whole number.")


def validate_price(price_str):
    """Validate price: must be a positive float."""
    try:
        price = float(price_str)
        if price <= 0:
            raise ValueError
        return round(price, 2)
    except ValueError:
        raise ValueError("Price must be a positive number (e.g. 12.50).")


# ─────────────────────────────────────────────
#  History Logger
# ─────────────────────────────────────────────

def log_history(data, action, item_name, details=""):
    """Append an action to the history log."""
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "item": item_name,
        "details": details
    }
    data["history"].append(entry)


# ─────────────────────────────────────────────
#  Core CRUD Operations
# ─────────────────────────────────────────────

def add_item(data):
    """Add a new stationery item to the inventory."""
    print("\n── Add New Item ──")
    try:
        name = validate_item_name(input("Item name       : "))
        if name in data["inventory"]:
            print(f"  [!] '{name}' already exists. Use 'Update Stock' to modify it.")
            return

        qty   = validate_quantity(input("Quantity        : "))
        price = validate_price(input("Price per unit  : ₹"))
        category = input("Category (e.g. Writing/Paper/Office) : ").strip() or "General"

        data["inventory"][name] = {
            "quantity": qty,
            "price": price,
            "category": category.title()
        }
        log_history(data, "ADD", name, f"Qty={qty}, Price=₹{price}, Category={category.title()}")
        save_data(data)
        print(f"  [✓] '{name}' added successfully.")

    except ValueError as e:
        print(f"  [✗] Validation Error: {e}")


def update_item(data):
    """Update quantity and/or price of an existing item."""
    print("\n── Update Item ──")
    name = validate_item_name(input("Item name to update : "))
    if name not in data["inventory"]:
        print(f"  [!] '{name}' not found in inventory.")
        return

    item = data["inventory"][name]
    print(f"  Current → Qty: {item['quantity']}  |  Price: ₹{item['price']}")

    try:
        new_qty_str   = input("New quantity   (press Enter to keep current): ").strip()
        new_price_str = input("New price      (press Enter to keep current): ").strip()

        changes = []
        if new_qty_str:
            new_qty = validate_quantity(new_qty_str)
            changes.append(f"Qty {item['quantity']}→{new_qty}")
            item["quantity"] = new_qty
        if new_price_str:
            new_price = validate_price(new_price_str)
            changes.append(f"Price ₹{item['price']}→₹{new_price}")
            item["price"] = new_price

        if changes:
            log_history(data, "UPDATE", name, ", ".join(changes))
            save_data(data)
            print(f"  [✓] '{name}' updated: {', '.join(changes)}")
        else:
            print("  [i] No changes made.")

    except ValueError as e:
        print(f"  [✗] Validation Error: {e}")


def delete_item(data):
    """Remove an item from the inventory."""
    print("\n── Delete Item ──")
    name = validate_item_name(input("Item name to delete : "))
    if name not in data["inventory"]:
        print(f"  [!] '{name}' not found.")
        return

    confirm = input(f"  Are you sure you want to delete '{name}'? (yes/no): ").strip().lower()
    if confirm == "yes":
        item = data["inventory"].pop(name)
        log_history(data, "DELETE", name, f"Qty={item['quantity']}, Price=₹{item['price']}")
        save_data(data)
        print(f"  [✓] '{name}' deleted.")
    else:
        print("  [i] Deletion cancelled.")


def view_inventory(data):
    """Display the full inventory in a formatted table."""
    print("\n── Current Inventory ──")
    inventory = data["inventory"]

    if not inventory:
        print("  [i] Inventory is empty.")
        return

    # Header
    print(f"\n  {'#':<4} {'Item':<25} {'Category':<15} {'Qty':>6} {'Price':>10}  {'Status'}")
    print("  " + "─" * 70)

    for i, (name, details) in enumerate(sorted(inventory.items()), 1):
        status = "⚠ LOW STOCK" if details["quantity"] <= LOW_STOCK_THRESHOLD else "OK"
        print(f"  {i:<4} {name:<25} {details['category']:<15} "
              f"{details['quantity']:>6} {'₹'+str(details['price']):>10}  {status}")

    print("  " + "─" * 70)
    total_value = sum(v["quantity"] * v["price"] for v in inventory.values())
    print(f"  Total items: {len(inventory)}   |   Total stock value: ₹{total_value:.2f}\n")


# ─────────────────────────────────────────────
#  Search
# ─────────────────────────────────────────────

def search_item(data):
    """Search inventory by item name or category."""
    print("\n── Search Item ──")
    keyword = input("Enter name or category to search: ").strip().lower()
    results = {
        name: details for name, details in data["inventory"].items()
        if keyword in name.lower() or keyword in details["category"].lower()
    }

    if not results:
        print(f"  [i] No items found matching '{keyword}'.")
        return

    print(f"\n  Results for '{keyword}':")
    print(f"  {'Item':<25} {'Category':<15} {'Qty':>6} {'Price':>10}")
    print("  " + "─" * 60)
    for name, details in results.items():
        print(f"  {name:<25} {details['category']:<15} "
              f"{details['quantity']:>6} {'₹'+str(details['price']):>10}")


# ─────────────────────────────────────────────
#  Reports
# ─────────────────────────────────────────────

def report_low_stock(data):
    """Generate a low-stock report."""
    print(f"\n── Low Stock Report (Threshold ≤ {LOW_STOCK_THRESHOLD} units) ──")
    low = {name: d for name, d in data["inventory"].items()
           if d["quantity"] <= LOW_STOCK_THRESHOLD}

    if not low:
        print("  [✓] All items are sufficiently stocked.")
        return

    print(f"\n  {'Item':<25} {'Category':<15} {'Qty':>6}")
    print("  " + "─" * 50)
    for name, details in sorted(low.items(), key=lambda x: x[1]["quantity"]):
        print(f"  {name:<25} {details['category']:<15} {details['quantity']:>6}  ← RESTOCK NEEDED")
    print(f"\n  Total low-stock items: {len(low)}")

    # Save to file
    filename = f"low_stock_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w") as f:
        f.write(f"Low Stock Report\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Threshold: ≤ {LOW_STOCK_THRESHOLD} units\n\n")
        f.write(f"{'Item':<25} {'Category':<15} {'Qty':>6}\n")
        f.write("─" * 50 + "\n")
        for name, details in sorted(low.items(), key=lambda x: x[1]["quantity"]):
            f.write(f"{name:<25} {details['category']:<15} {details['quantity']:>6}\n")
    print(f"  [✓] Report saved as '{filename}'")


def report_history(data):
    """Display the full stock history log."""
    print("\n── Stock History Log ──")
    history = data["history"]

    if not history:
        print("  [i] No history recorded yet.")
        return

    print(f"\n  {'#':<4} {'Timestamp':<22} {'Action':<10} {'Item':<25} {'Details'}")
    print("  " + "─" * 90)
    for i, entry in enumerate(reversed(history[-50:]), 1):  # show last 50
        print(f"  {i:<4} {entry['timestamp']:<22} {entry['action']:<10} "
              f"{entry['item']:<25} {entry['details']}")

    # Save to file
    filename = f"history_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w") as f:
        f.write(f"Stock History Report\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"{'Timestamp':<22} {'Action':<10} {'Item':<25} {'Details'}\n")
        f.write("─" * 90 + "\n")
        for entry in history:
            f.write(f"{entry['timestamp']:<22} {entry['action']:<10} "
                    f"{entry['item']:<25} {entry['details']}\n")
    print(f"\n  [✓] Full history saved as '{filename}'")


def set_threshold(data):
    """Change the low-stock threshold."""
    global LOW_STOCK_THRESHOLD
    print(f"\n── Set Low-Stock Threshold (current: {LOW_STOCK_THRESHOLD}) ──")
    try:
        new_val = validate_quantity(input("New threshold value: "))
        LOW_STOCK_THRESHOLD = new_val
        print(f"  [✓] Threshold updated to {LOW_STOCK_THRESHOLD} units.")
    except ValueError as e:
        print(f"  [✗] {e}")


# ─────────────────────────────────────────────
#  Main Menu
# ─────────────────────────────────────────────

MENU = """
╔══════════════════════════════════════════╗
║      Stationery Management System       ║
╠══════════════════════════════════════════╣
║  1. View Inventory                      ║
║  2. Add Item                            ║
║  3. Update Item                         ║
║  4. Delete Item                         ║
║  5. Search Item                         ║
║─────────────────────────────────────────║
║  6. Low-Stock Report                    ║
║  7. Stock History Report                ║
║  8. Set Low-Stock Threshold             ║
║─────────────────────────────────────────║
║  0. Exit                                ║
╚══════════════════════════════════════════╝
"""


def main():
    data = load_data()
    print("\n  Welcome to the Stationery Management System!")

    while True:
        print(MENU)
        choice = input("  Enter your choice: ").strip()

        if choice == "1":
            view_inventory(data)
        elif choice == "2":
            add_item(data)
        elif choice == "3":
            update_item(data)
        elif choice == "4":
            delete_item(data)
        elif choice == "5":
            search_item(data)
        elif choice == "6":
            report_low_stock(data)
        elif choice == "7":
            report_history(data)
        elif choice == "8":
            set_threshold(data)
        elif choice == "0":
            print("\n  Goodbye! Data saved.\n")
            break
        else:
            print("  [!] Invalid choice. Please enter a number from the menu.")


if __name__ == "__main__":
    main()
