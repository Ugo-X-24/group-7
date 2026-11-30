"""
Simple Customer Grouping (no installs needed - pure Python)

Put a file called sales.csv next to this script with columns:
    customer_id, order_date, amount
Example row:  C001, 2026-03-15, 45.50

If sales.csv is not found, it uses a few demo customers.
"""

import csv
import os
from datetime import date, datetime

# ---------- Settings you can change ----------
INPUT_FILE = "sales.csv"
OUTPUT_FILE = "customer_groups.csv"
VIP_SPEND = 500        # spent at least this much -> VIP
REGULAR_ORDERS = 5     # at least this many orders -> Regular
ACTIVE_DAYS = 90       # bought within this many days -> still active
# ---------------------------------------------


def load_orders():
    """Return a list of (customer_id, order_date, amount)."""
    if not os.path.exists(INPUT_FILE):
        print(f"'{INPUT_FILE}' not found, using demo data.\n")
        return [
            ("Ada", date(2026, 11, 20), 300), ("Ada", date(2026, 11, 1), 250),
            ("Ada", date(2026, 10, 10), 200), ("Bola", date(2026, 11, 25), 40),
            ("Chidi", date(2026, 3, 5), 60), ("Chidi", date(2026, 2, 1), 80),
            ("Dayo", date(2026, 11, 28), 20), ("Emeka", date(2026, 11, 15), 30),
            ("Emeka", date(2026, 11, 2), 25), ("Emeka", date(2026, 10, 20), 35),
            ("Emeka", date(2026, 10, 5), 45), ("Emeka", date(2026, 9, 12), 40),
            ("Femi", date(2025, 6, 1), 150),
        ]

    orders = []
    with open(INPUT_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            orders.append((
                row["customer_id"].strip(),
                datetime.strptime(row["order_date"].strip(), "%Y-%m-%d").date(),
                float(row["amount"]),
            ))
    return orders


def group_customer(total_spent, num_orders, days_since_last):
    """Decide which group a customer belongs to."""
    if days_since_last > 180:
        return "Lost"
    if days_since_last > ACTIVE_DAYS:
        return "At Risk"
    if total_spent >= VIP_SPEND:
        return "VIP"
    if num_orders >= REGULAR_ORDERS:
        return "Regular"
    if num_orders == 1:
        return "New"
    return "Occasional"


def main():
    orders = load_orders()
    today = max(order[1] for order in orders)  # newest order in the data

    # Add up each customer's orders
    customers = {}
    for customer_id, order_date, amount in orders:
        c = customers.setdefault(
            customer_id, {"spent": 0, "orders": 0, "last": order_date})
        c["spent"] += amount
        c["orders"] += 1
        if order_date > c["last"]:
            c["last"] = order_date

    # Put each customer in a group
    results = []
    for customer_id, c in customers.items():
        days = (today - c["last"]).days
        group = group_customer(c["spent"], c["orders"], days)
        results.append([customer_id, c["orders"], round(c["spent"], 2), days, group])

    # Show the results
    print(f"{'Customer':<10}{'Orders':>7}{'Spent':>10}{'Days ago':>10}  Group")
    print("-" * 50)
    for r in sorted(results, key=lambda r: r[4]):
        print(f"{r[0]:<10}{r[1]:>7}{r[2]:>10}{r[3]:>10}  {r[4]}")

    # Count customers in each group
    print("\nCustomers per group:")
    counts = {}
    for r in results:
        counts[r[4]] = counts.get(r[4], 0) + 1
    for group, count in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {group}: {count}")

    # Save to a file you can open in Excel
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["customer_id", "orders", "total_spent",
                         "days_since_last_order", "group"])
        writer.writerows(results)
    print(f"\nSaved to {OUTPUT_FILE}")


main()
