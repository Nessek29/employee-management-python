#!/usr/bin/env python3
"""
Employee Management System - Main Application
A comprehensive CLI application for managing employees
"""

import os
import sys
from datetime import datetime
from src.employee import Employee, EmployeeManager


def print_header():
    """Print application header"""
    print("=" * 60)
    print(" EMPLOYEE MANAGEMENT SYSTEM")
    print("=" * 60)
    print("A comprehensive employee management solution")
    print("Built with Python and SQLite")
    print("=" * 60)


def print_menu():
    """Print main menu options"""
    print("\n MAIN MENU")
    print("-" * 30)
    print("1.  Add New Employee")
    print("2.  View All Employees")
    print("3.  Search Employees")
    print("4.  Update Employee")
    print("5.  Delete Employee")
    print("6.  Department Statistics")
    print("7.  Export to CSV")
    print("8.  Import from CSV")
    print("9.  View Employee Details")
    print("0.  Exit")
    print("-" * 30)


def get_employee_input() -> Employee:
    """Get employee information from user input"""
    print("\n ADD NEW EMPLOYEE")
    print("-" * 30)
    
    # Validate name (letters and spaces only, minimum 2 characters)
    while True:
        name = input("Full Name: ").strip()
        if len(name) < 2:
            print(" Name must be at least 2 characters long")
            continue
        # Check if name contains only letters and spaces
        if not all(c.isalpha() or c.isspace() for c in name):
            print(" Name can only contain letters and spaces")
            continue
        break
    
    # Validate position
    while True:
        position = input("Position: ").strip()
        if len(position) < 2:
            print(" Position must be at least 2 characters long")
            continue
        break
    
    # Validate department
    while True:
        department = input("Department: ").strip()
        if len(department) < 2:
            print(" Department must be at least 2 characters long")
            continue
        break
    
    # Validate salary
    while True:
        try:
            salary = float(input("Salary: $"))
            if salary < 0:
                print(" Salary cannot be negative")
                continue
            break
        except ValueError:
            print(" Please enter a valid salary amount")
    
    # Validate hire date
    while True:
        hire_date = input("Hire Date (YYYY-MM-DD): ").strip()
        if not hire_date:
            hire_date = datetime.now().strftime("%Y-%m-%d")
            break
        try:
            datetime.strptime(hire_date, "%Y-%m-%d")
            break
        except ValueError:
            print(" Please enter date in YYYY-MM-DD format")
    
    # Validate email format
    while True:
        email = input("Email: ").strip()
        if not email:
            break
        if "@" not in email or "." not in email:
            print(" Please enter a valid email format")
            continue
        break
    
    # Validate phone (optional but if provided, should be reasonable)
    while True:
        phone = input("Phone: ").strip()
        if not phone:
            break
        if len(phone) < 10:
            print(" Phone number seems too short")
            continue
        break
    
    return Employee(
        name=name,
        position=position,
        department=department,
        salary=salary,
        hire_date=hire_date,
        email=email,
        phone=phone
    )


def display_employees(employees: list):
    """Display list of employees in a formatted table"""
    if not employees:
        print(" No employees found")
        return
    
    print(f"\n EMPLOYEES ({len(employees)} found)")
    print("-" * 100)
    print(f"{'ID':<5} {'Name':<20} {'Position':<15} {'Department':<15} {'Salary':<10} {'Hire Date':<12}")
    print("-" * 100)
    
    for emp in employees:
        print(f"{emp.employee_id:<5} {emp.name:<20} {emp.position:<15} {emp.department:<15} ${emp.salary:<9.2f} {emp.hire_date:<12}")


def display_employee_details(employee: Employee):
    """Display detailed employee information"""
    if not employee:
        print(" Employee not found")
        return
    
    print(f"\n EMPLOYEE DETAILS")
    print("-" * 40)
    print(f"ID: {employee.employee_id}")
    print(f"Name: {employee.name}")
    print(f"Position: {employee.position}")
    print(f"Department: {employee.department}")
    print(f"Salary: ${employee.salary:,.2f}")
    print(f"Hire Date: {employee.hire_date}")
    print(f"Email: {employee.email}")
    print(f"Phone: {employee.phone}")


def display_department_statistics(stats: dict):
    """Display department statistics"""
    if not stats:
        print(" No department statistics available")
        return
    
    print(f"\nDEPARTMENT STATISTICS")
    print("-" * 80)
    print(f"{'Department':<20} {'Employees':<10} {'Avg Salary':<12} {'Min Salary':<12} {'Max Salary':<12}")
    print("-" * 80)
    
    for dept, data in stats.items():
        print(f"{dept:<20} {data['employee_count']:<10} ${data['avg_salary']:<11.2f} ${data['min_salary']:<11.2f} ${data['max_salary']:<11.2f}")


def main():
    """Main application function"""
    print_header()
    
    # Initialize employee manager
    manager = EmployeeManager()
    
    # Add some sample data if database is empty
    if not manager.get_all_employees():
        print("Adding sample employees...")
        sample_employees = [
            Employee("John Smith", "Software Developer", "IT", 75000, "2023-01-15", "john.smith@company.com", "555-0101"),
            Employee("Sarah Johnson", "Project Manager", "IT", 85000, "2022-03-20", "sarah.johnson@company.com", "555-0102"),
            Employee("Mike Wilson", "HR Manager", "Human Resources", 70000, "2021-06-10", "mike.wilson@company.com", "555-0103"),
            Employee("Lisa Brown", "Accountant", "Finance", 65000, "2023-02-01", "lisa.brown@company.com", "555-0104"),
            Employee("David Lee", "Software Developer", "IT", 78000, "2022-11-15", "david.lee@company.com", "555-0105")
        ]
        
        for emp in sample_employees:
            manager.add_employee(emp)
    
    while True:
        print_menu()
        
        try:
            choice = input("\nEnter your choice (0-9): ").strip()
            
            if choice == "0":
                print("\n Thank you for using Employee Management System!")
                print("Goodbye! ")
                break
            
            elif choice == "1":
                employee = get_employee_input()
                manager.add_employee(employee)
            
            elif choice == "2":
                employees = manager.get_all_employees()
                display_employees(employees)
            
            elif choice == "3":
                search_term = input("Enter search term (name, position, or department): ").strip()
                if search_term:
                    employees = manager.search_employees(search_term)
                    display_employees(employees)
                else:
                    print(" Please enter a search term")
            
            elif choice == "4":
                try:
                    emp_id = int(input("Enter Employee ID to update: "))
                    employee = manager.get_employee(emp_id)
                    if employee:
                        display_employee_details(employee)
                        print("\nEnter new information (press Enter to keep current value):")
                        
                        new_name = input(f"Name [{employee.name}]: ").strip() or employee.name
                        new_position = input(f"Position [{employee.position}]: ").strip() or employee.position
                        new_department = input(f"Department [{employee.department}]: ").strip() or employee.department
                        
                        while True:
                            try:
                                new_salary = input(f"Salary [${employee.salary}]: ").strip()
                                new_salary = float(new_salary) if new_salary else employee.salary
                                break
                            except ValueError:
                                print(" Please enter a valid salary")
                        
                        new_hire_date = input(f"Hire Date [{employee.hire_date}]: ").strip() or employee.hire_date
                        new_email = input(f"Email [{employee.email}]: ").strip() or employee.email
                        new_phone = input(f"Phone [{employee.phone}]: ").strip() or employee.phone
                        
                        updated_employee = Employee(
                            employee_id=employee.employee_id,
                            name=new_name,
                            position=new_position,
                            department=new_department,
                            salary=new_salary,
                            hire_date=new_hire_date,
                            email=new_email,
                            phone=new_phone
                        )
                        
                        manager.update_employee(updated_employee)
                    else:
                        print(" Employee not found")
                except ValueError:
                    print(" Please enter a valid Employee ID")
            
            elif choice == "5":
                try:
                    emp_id = int(input("Enter Employee ID to delete: "))
                    employee = manager.get_employee(emp_id)
                    if employee:
                        display_employee_details(employee)
                        confirm = input("\n  Are you sure you want to delete this employee? (yes/no): ").strip().lower()
                        if confirm == "yes":
                            manager.delete_employee(emp_id)
                        else:
                            print(" Deletion cancelled")
                    else:
                        print(" Employee not found")
                except ValueError:
                    print(" Please enter a valid Employee ID")
            
            elif choice == "6":
                stats = manager.get_department_statistics()
                display_department_statistics(stats)
            
            elif choice == "7":
                filename = input("Enter filename for export (default: employees_export.csv): ").strip()
                if not filename:
                    filename = "data/employees_export.csv"
                manager.export_employees_to_csv(filename)
            
            elif choice == "8":
                filename = input("Enter CSV filename to import: ").strip()
                if filename and os.path.exists(filename):
                    imported = manager.import_employees_from_csv(filename)
                    print(f" Imported {imported} employees")
                else:
                    print(" File not found")
            
            elif choice == "9":
                try:
                    emp_id = int(input("Enter Employee ID: "))
                    employee = manager.get_employee(emp_id)
                    display_employee_details(employee)
                except ValueError:
                    print(" Please enter a valid Employee ID")
            
            else:
                print("Invalid choice. Please enter a number between 0-9.")
            
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\n Application interrupted. Goodbye!")
            break
        except Exception as e:
            print(f" An error occurred: {e}")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
