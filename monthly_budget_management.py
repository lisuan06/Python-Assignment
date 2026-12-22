from datetime import datetime
import matplotlib.pyplot as plt


# Tuple: predefined expense categories (immutable)
CATEGORIES = ("Food", "Transport", "Entertainment", "Academic", "Others")

# Fixed day order for weekly bar chart
DAYS_OF_WEEK = (
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
)


class Expense:
    """Represents a single student expense record."""

    def __init__(self, expense_id: int, amount: float, category: str, date_str: str, description: str):
        self.expense_id = expense_id
        self.amount = amount
        self.category = category
        self.date_str = date_str
        self.description = description

    def display_expense(self) -> str:
        """Return a formatted single-line summary of the expense."""
        return (
            f"ID: {self.expense_id:<3} | "
            f"RM {self.amount:>8.2f} | "
            f"{self.category:<13} | "
            f"{self.date_str:<10} | "
            f"{self.description}"
        )

    def get_weekday(self) -> str:
        """Convert stored DD/MM/YYYY date into weekday name."""
        dt = datetime.strptime(self.date_str, "%d/%m/%Y")
        return dt.strftime("%A")


# -------------------- Validation Helpers --------------------

def parse_positive_float(prompt: str) -> float:
    """Prompt until user enters a valid positive float."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value <= 0:
                print("Error: Amount must be greater than zero.")
            else:
                return value
        except ValueError:
            print("Error: Please enter a valid number.")


def parse_date(prompt: str) -> str:
    """Prompt until user enters a valid date in DD/MM/YYYY format."""
    while True:
        raw = input(prompt).strip().replace("-", "/")
        try:
            dt = datetime.strptime(raw, "%d/%m/%Y")
            return dt.strftime("%d/%m/%Y")
        except ValueError:
            print("Error: Invalid date format. Please use DD/MM/YYYY (e.g., 14/04/2026).")


def select_category() -> str:
    """Display predefined categories and return the selected one."""
    print("\nSelect Category:")
    for idx, cat in enumerate(CATEGORIES, start=1):
        print(f"  {idx}. {cat}")

    while True:
        choice = input("Enter category number or name: ").strip()
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(CATEGORIES):
                return CATEGORIES[idx - 1]
        for cat in CATEGORIES:
            if choice.lower() == cat.lower():
                return cat
        print("Error: Category must belong to the predefined list.")


# -------------------- Core Business Logic --------------------

def set_monthly_budget() -> float:
    """Collect and validate the monthly budget."""
    budget = parse_positive_float("Enter monthly budget (RM): ")
    print(f"Monthly budget successfully set to RM {budget:.2f}.")
    return budget


def add_expense(expense_list: list, next_id: int) -> int:
    """Collect, validate, and append a new Expense record."""
    print("\n--- Add New Expense ---")
    amount = parse_positive_float("Enter expense amount (RM): ")
    category = select_category()
    date_str = parse_date("Enter expense date (DD/MM/YYYY): ")
    description = input("Enter description: ").strip() or "No description"

    new_expense = Expense(next_id, amount, category, date_str, description)
    expense_list.append(new_expense)
    print(f"Expense successfully recorded! ({new_expense.display_expense()})")
    return next_id + 1


def display_expenses(expense_list: list) -> None:
    """Display all recorded expenses in a formatted table."""
    print("\n--- Recorded Expenses ---")
    if not expense_list:
        print("No expenses recorded yet.")
        return

    print("-" * 72)
    for exp in expense_list:
        print(exp.display_expense())
    print("-" * 72)


def delete_expense(expense_list: list) -> bool:
    """Delete an expense record by its ID. Returns True if deleted."""
    if not expense_list:
        print("No expenses to delete.")
        return False

    display_expenses(expense_list)
    choice = input("Do you want to delete a record? (Y/N): ").strip().upper()
    if choice != "Y":
        return False

    try:
        target_id = int(input("Enter the Expense ID to delete: ").strip())
    except ValueError:
        print("Error: Please enter a valid integer ID.")
        return False

    for i, exp in enumerate(expense_list):
        if exp.expense_id == target_id:
            removed = expense_list.pop(i)
            print(f"Deleted: {removed.display_expense()}")
            return True

    print(f"Error: Expense ID {target_id} not found.")
    return False


def calculate_total(expense_list: list) -> float:
    """Calculate total expenses across all records."""
    total = 0.0
    for exp in expense_list:
        total += exp.amount
    return total


def calculate_remaining_budget(monthly_budget: float, total_expenses: float) -> tuple:
    """Return (remaining_budget, status_message, warning_message)."""
    remaining = monthly_budget - total_expenses
    if total_expenses < monthly_budget:
        return remaining, "Within Budget", "You are within your budget!"
    elif total_expenses == monthly_budget:
        return remaining, "Budget Fully Used", "Notice: You have used 100% of your monthly budget."
    else:
        return remaining, "Exceeded Budget", "Warning! You have exceeded your budget!"


def analyse_categories(expense_list: list) -> tuple:
    """Group expenses by category and return (category_totals, highest_category)."""
    category_totals = {cat: 0.0 for cat in CATEGORIES}
    for exp in expense_list:
        category_totals[exp.category] += exp.amount

    if not expense_list:
        return category_totals, "None"

    highest_cat = max(category_totals, key=category_totals.get)
    return category_totals, highest_cat


def analyse_daily_spending(expense_list: list) -> tuple:
    """Return (weekday_totals_dict, average_daily_spending)."""
    weekday_totals = {day: 0.0 for day in DAYS_OF_WEEK}
    unique_dates = set()

    for exp in expense_list:
        weekday_totals[exp.get_weekday()] += exp.amount
        unique_dates.add(exp.date_str)

    if unique_dates:
        avg_daily = calculate_total(expense_list) / len(unique_dates)
    else:
        avg_daily = 0.0

    return weekday_totals, avg_daily


# -------------------- Dashboard Visualisation --------------------

def display_dashboard(monthly_budget: float, expense_list: list) -> None:
    """Print summary indicators and render Pie + Bar charts using Matplotlib."""
    total_expenses = calculate_total(expense_list)
    remaining, status, warning = calculate_remaining_budget(monthly_budget, total_expenses)
    category_totals, highest_cat = analyse_categories(expense_list)
    weekday_totals, avg_daily = analyse_daily_spending(expense_list)

    print("\n================ STUDENT EXPENSE DASHBOARD ================")
    print(f"Monthly Budget       : RM {monthly_budget:.2f}")
    print(f"Total Expenses       : RM {total_expenses:.2f}")
    print(f"Remaining Budget     : RM {remaining:.2f}")
    print(f"Average Daily Spend  : RM {avg_daily:.2f}")
    print(f"Highest Category     : {highest_cat}")
    print(f"Budget Status        : {status} ({warning})")
    print("===========================================================")

    if not expense_list:
        print("Add at least one expense to generate charts.")
        return

    # Filter out 0-value categories for a clean pie chart
    pie_labels = [cat for cat, amt in category_totals.items() if amt > 0]
    pie_values = [amt for amt in category_totals.values() if amt > 0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))
    fig.suptitle(
        f"Student Expense Dashboard\n"
        f"Monthly Budget: RM {monthly_budget:.2f}   |   "
        f"Total Expenses: RM {total_expenses:.2f}   |   "
        f"Remaining Budget: RM {remaining:.2f}",
        fontsize=13,
        fontweight="bold"
    )

    # Visual 1: Pie Chart (Category Distribution)
    ax1.pie(
        pie_values,
        labels=pie_labels,
        autopct="%1.1f%%",
        startangle=90
    )
    ax1.set_title("Spending Distribution by Category")

    # Visual 2: Bar Chart (Daily Expenses across Weekdays)
    days = list(DAYS_OF_WEEK)
    amounts = [weekday_totals[d] for d in days]
    ax2.bar(days, amounts)
    ax2.set_title("Daily Expenses Analysis")
    ax2.set_xlabel("Days")
    ax2.set_ylabel("Expenses (RM)")
    ax2.tick_params(axis="x", rotation=30)

    # Footer annotation for Highest Category & Budget Status
    status_color = "green" if remaining >= 0 else "red"
    fig.text(
        0.5, 0.02,
        f"Highest Spending Category: {highest_cat}   |   "
        f"Average Daily Spending: RM {avg_daily:.2f}   |   "
        f"Budget Status: {status} — {warning}",
        ha="center",
        fontsize=10,
        color=status_color,
        fontweight="bold"
    )

    plt.tight_layout(rect=[0, 0.06, 1, 0.88])
    plt.show()


# -------------------- Main Program Loop --------------------

def main() -> None:
    print("=== Student Expense Tracker and Budget Management System ===")
    expense_list = []
    next_id = 1
    monthly_budget = set_monthly_budget()

    choice = ""
    while choice != "5":
        print("\n--- MAIN MENU ---")
        print("1. Add Expense")
        print("2. View / Delete Expenses")
        print("3. Manage Monthly Budget")
        print("4. View Dashboard")
        print("5. Exit")
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            next_id = add_expense(expense_list, next_id)
        elif choice == "2":
            display_expenses(expense_list)
            if expense_list:
                delete_expense(expense_list)
        elif choice == "3":
            monthly_budget = set_monthly_budget()
        elif choice == "4":
            display_dashboard(monthly_budget, expense_list)
        elif choice == "5":
            print("Exiting program. Thank you for using Student Expense Tracker!")
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()