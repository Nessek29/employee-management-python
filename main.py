#!/usr/bin/env python3
"""Employee Management System: the menu, the questions and the tables."""

import argparse
import sys
from dataclasses import replace

from src.employee import CLEANERS, DEFAULT_DB, Employee, EmployeeError, EmployeeManager

LABELS = {
    "name": "Full name",
    "position": "Position",
    "department": "Department",
    "salary": "Salary",
    "hire_date": "Hire date (YYYY-MM-DD, empty for today)",
    "email": "Email (optional)",
    "phone": "Phone (optional)",
}

SAMPLES = [
    ("John Smith", "Software Developer", "IT", 75000, "2023-01-15", "john.smith@example.com", "555-555-0101"),
    ("Sarah Johnson", "Project Manager", "IT", 85000, "2022-03-20", "sarah.johnson@example.com", "555-555-0102"),
    ("Mike Wilson", "HR Manager", "Human Resources", 70000, "2021-06-10", "mike.wilson@example.com", "555-555-0103"),
    ("Lisa Brown", "Accountant", "Finance", 65000, "2023-02-01", "lisa.brown@example.com", "555-555-0104"),
    ("David Lee", "Software Developer", "IT", 78000, "2022-11-15", "david.lee@example.com", "555-555-0105"),
]


# Asking questions

def ask(column: str) -> str:
    """Ask until the answer is valid."""
    while True:
        try:
            return CLEANERS[column](input(f"{LABELS[column]}: "))
        except EmployeeError as error:
            print(f"  {error}")


def ask_change(column: str, current):
    """Ask for a new value. Enter keeps the current one, and "-" clears an optional one."""
    optional = column in ("email", "phone")
    hint = ' ("-" to clear)' if optional and current else ""
    label = LABELS[column].split(" (")[0]
    while True:
        answer = input(f"{label} [{current}]{hint}: ").strip()
        if not answer:
            return current
        if optional and answer == "-":
            return ""
        try:
            return CLEANERS[column](answer)
        except EmployeeError as error:
            print(f"  {error}")


def ask_employee(manager: EmployeeManager) -> Employee:
    answer = input("Employee ID: ").strip()
    employee = manager.get(int(answer)) if answer.isascii() and answer.isdigit() and len(answer) < 19 else None
    if not employee:
        raise EmployeeError(f"There is no employee with ID {answer or '(empty)'}")
    return employee


# Showing results

def show_table(headings, rows, right=()):
    """Print a table with columns wide enough for their contents."""
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [max(len(row[i]) for row in [headings, *rows]) for i in range(len(headings))]
    for number, row in enumerate([headings, *rows]):
        cells = [cell.rjust(width) if i in right else cell.ljust(width)
                 for i, (cell, width) in enumerate(zip(row, widths))]
        print("  ".join(cells).rstrip())
        if number == 0:
            print("  ".join("-" * width for width in widths))


def show_employees(employees):
    if not employees:
        print("No employees found")
        return
    show_table(["ID", "Name", "Position", "Department", "Salary", "Hired"],
               [[e.employee_id, e.name, e.position, e.department, f"${e.salary:,.2f}", e.hire_date]
                for e in employees], right=(0, 4))


def show_details(employee: Employee):
    print(f"\nID:         {employee.employee_id}")
    print(f"Name:       {employee.name}")
    print(f"Position:   {employee.position}")
    print(f"Department: {employee.department}")
    print(f"Salary:     ${employee.salary:,.2f}")
    print(f"Hired:      {employee.hire_date}")
    print(f"Email:      {employee.email or '-'}")
    print(f"Phone:      {employee.phone or '-'}")


# Menu choices

def add(manager):
    employee = Employee(**{column: ask(column) for column in CLEANERS})
    print(f"Added {employee.name} with ID {manager.add(employee)}")


def view_all(manager):
    show_employees(manager.all())


def search(manager):
    term = input("Search for a name, position or department: ").strip()
    if not term:
        raise EmployeeError("Please type something to search for")
    show_employees(manager.search(term))


def details(manager):
    show_details(ask_employee(manager))


def update(manager):
    employee = ask_employee(manager)
    print("Press Enter to keep a value.")
    changes = {column: ask_change(column, getattr(employee, column)) for column in CLEANERS}
    manager.update(replace(employee, **changes))
    print("Saved")


def delete(manager):
    employee = ask_employee(manager)
    show_details(employee)
    if input("\nDelete this employee? (yes/no): ").strip().lower() in ("yes", "y"):
        manager.delete(employee.employee_id)
        print(f"Deleted {employee.name}")
    else:
        print("Nothing was deleted")


def statistics(manager):
    stats = manager.department_statistics()
    if not stats:
        print("No employees yet")
        return
    show_table(["Department", "Employees", "Average", "Lowest", "Highest"],
               [[s["department"], s["employees"],
                 *(f"${s[key]:,.2f}" for key in ("average", "lowest", "highest"))] for s in stats],
               right=(1, 2, 3, 4))


def export_csv(manager):
    filename = input("File name [employees_export.csv]: ").strip() or "employees_export.csv"
    print(f"Exported {manager.export_csv(filename)} employees to {filename}")


def import_csv(manager):
    filename = input("CSV file to import: ").strip()
    if not filename:
        raise EmployeeError("Please type a file name")
    added, problems = manager.import_csv(filename)
    print(f"Added {added} employees")
    if problems:
        print(f"Skipped {len(problems)}:")
        for problem in problems:
            print(f"  {problem}")


def add_samples(manager):
    added = 0
    for sample in SAMPLES:
        try:
            manager.add(Employee(**dict(zip(CLEANERS, sample))))
            added += 1
        except EmployeeError:
            pass  # this sample is already there
    print(f"Added {added} sample employees")


MENU = {
    "1": ("Add an employee", add),
    "2": ("View all employees", view_all),
    "3": ("Search", search),
    "4": ("View details", details),
    "5": ("Update an employee", update),
    "6": ("Delete an employee", delete),
    "7": ("Department statistics", statistics),
    "8": ("Export to CSV", export_csv),
    "9": ("Import from CSV", import_csv),
    "s": ("Add sample employees", add_samples),
}


def run(manager):
    print("EMPLOYEE MANAGEMENT SYSTEM")
    while True:
        print()
        for key, (label, _) in MENU.items():
            print(f"{key}. {label}")
        print("0. Exit")

        choice = input("\nChoose: ").strip().lower()
        if choice == "0":
            return
        if choice not in MENU:
            print("Please choose something from the menu")
            continue
        print()
        try:
            MENU[choice][1](manager)
        except EmployeeError as error:
            print(error)


def main():
    parser = argparse.ArgumentParser(description="Manage employee records.")
    parser.add_argument("--db", default=DEFAULT_DB, help="database file to use (default: %(default)s)")
    try:
        run(EmployeeManager(parser.parse_args().db))
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    sys.exit(main())
