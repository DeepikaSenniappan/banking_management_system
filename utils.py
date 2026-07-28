
"""
utils.py
Reusable utility functions for Banking Management System
"""

from datetime import datetime
import math


CONSOLE_WIDTH = 72


def print_header(title, width=CONSOLE_WIDTH):
    """Render a consistent header for every console module."""
    print("\n" + "=" * width)
    print(str(title).center(width))
    print("=" * width)


def print_line(width=CONSOLE_WIDTH):
    print("-" * width)


def print_menu(title, items, back_label="Back"):
    """Print a consistently aligned numbered menu."""
    print_header(title)
    for number, label in items:
        print(f"  {str(number):>2}. {label}")
    if back_label:
        print(f"  {len(items) + 1:>2}. {back_label}")
    print_line()


def print_fields(fields, label_width=26):
    """Print profile and summary fields in aligned columns."""
    for label, value in fields:
        print(f"{label:<{label_width}}: {value}")


def print_table(rows, headers=None):
    """Dependency-free aligned renderer for SQL report rows."""
    rows = list(rows)
    if not rows:
        print("No records found.")
        return
    headers = headers or [f"Column {i + 1}" for i in range(len(rows[0]))]
    values = [["" if value is None else str(value) for value in row] for row in rows]
    widths = [len(str(header)) for header in headers]
    for row in values:
        widths = [max(width, len(value)) for width, value in zip(widths, row)]
    line = "+".join("-" * (width + 2) for width in widths)
    print(line)
    print(" | ".join(f"{header:<{width}}" for header, width in zip(headers, widths)))
    print(line)
    for row in values:
        print(" | ".join(f"{value:<{width}}" for value, width in zip(row, widths)))
    print(line)


def format_currency(amount):
    try:
        return f"₹{float(amount):,.2f}"
    except Exception:
        return "₹0.00"


def confirm_action(message="Are you sure? (Y/N): "):
    choice = input(message).strip().lower()
    return choice == "y"


def pause():
    input("\nPress Enter to continue...")


def calculate_emi(principal, annual_rate, months):
    principal = float(principal)
    annual_rate = float(annual_rate)
    months = int(months)

    monthly_rate = annual_rate / (12 * 100)

    if monthly_rate == 0:
        return round(principal / months, 2)

    emi = (
        principal
        * monthly_rate
        * math.pow(1 + monthly_rate, months)
    ) / (
        math.pow(1 + monthly_rate, months) - 1
    )

    return round(emi, 2)


def calculate_fd_maturity(principal, annual_rate, years):
    principal = float(principal)
    annual_rate = float(annual_rate)
    years = float(years)

    maturity = principal + (principal * annual_rate * years / 100)
    return round(maturity, 2)


def current_date():
    return datetime.now().strftime("%Y-%m-%d")


def validate_menu_choice(choice, start, end):
    try:
        value = int(choice)
        return start <= value <= end
    except Exception:
        return False


def display_success(message):
    print(f"\n✅ {message}")


def display_error(message):
    print(f"\n❌ {message}")


def display_info(message):
    print(f"\nℹ️ {message}")
