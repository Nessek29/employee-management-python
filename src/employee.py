"""
Employee Management System - Employee Model
A comprehensive employee management system with database operations
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
import json


class Employee:
    """Employee model representing an employee in the system"""
    
    def __init__(self, employee_id: int = None, name: str = "", 
                 position: str = "", department: str = "", 
                 salary: float = 0.0, hire_date: str = "", 
                 email: str = "", phone: str = ""):
        self.employee_id = employee_id
        self.name = name
        self.position = position
        self.department = department
        self.salary = salary
        self.hire_date = hire_date
        self.email = email
        self.phone = phone
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert employee to dictionary"""
        return {
            'employee_id': self.employee_id,
            'name': self.name,
            'position': self.position,
            'department': self.department,
            'salary': self.salary,
            'hire_date': self.hire_date,
            'email': self.email,
            'phone': self.phone
        }
    
    def __str__(self) -> str:
        return f"Employee(ID: {self.employee_id}, Name: {self.name}, Position: {self.position})"


class EmployeeManager:
    """Main class for managing employee operations"""
    
    def __init__(self, db_path: str = "data/employees.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the SQLite database with employee table"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create employees table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS employees (
                        employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        position TEXT NOT NULL,
                        department TEXT NOT NULL,
                        salary REAL NOT NULL,
                        hire_date TEXT NOT NULL,
                        email TEXT UNIQUE,
                        phone TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create departments table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS departments (
                        department_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        manager TEXT,
                        budget REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                print("✅ Database initialized successfully")
                
        except sqlite3.Error as e:
            print(f"❌ Database initialization error: {e}")
    
    def add_employee(self, employee: Employee) -> bool:
        """Add a new employee to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO employees (name, position, department, salary, hire_date, email, phone)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (employee.name, employee.position, employee.department, 
                      employee.salary, employee.hire_date, employee.email, employee.phone))
                
                conn.commit()
                print(f"✅ Employee '{employee.name}' added successfully")
                return True
                
        except sqlite3.Error as e:
            print(f"❌ Error adding employee: {e}")
            return False
    
    def get_employee(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT * FROM employees WHERE employee_id = ?', (employee_id,))
                row = cursor.fetchone()
                
                if row:
                    return Employee(
                        employee_id=row[0],
                        name=row[1],
                        position=row[2],
                        department=row[3],
                        salary=row[4],
                        hire_date=row[5],
                        email=row[6],
                        phone=row[7]
                    )
                return None
                
        except sqlite3.Error as e:
            print(f"❌ Error getting employee: {e}")
            return None
    
    def get_all_employees(self) -> List[Employee]:
        """Get all employees"""
        employees = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT * FROM employees ORDER BY name')
                rows = cursor.fetchall()
                
                for row in rows:
                    employee = Employee(
                        employee_id=row[0],
                        name=row[1],
                        position=row[2],
                        department=row[3],
                        salary=row[4],
                        hire_date=row[5],
                        email=row[6],
                        phone=row[7]
                    )
                    employees.append(employee)
                    
        except sqlite3.Error as e:
            print(f"❌ Error getting employees: {e}")
        
        return employees
    
    def update_employee(self, employee: Employee) -> bool:
        """Update an existing employee"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE employees 
                    SET name = ?, position = ?, department = ?, salary = ?, 
                        hire_date = ?, email = ?, phone = ?
                    WHERE employee_id = ?
                ''', (employee.name, employee.position, employee.department,
                      employee.salary, employee.hire_date, employee.email,
                      employee.phone, employee.employee_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    print(f"✅ Employee '{employee.name}' updated successfully")
                    return True
                else:
                    print(f"❌ Employee with ID {employee.employee_id} not found")
                    return False
                    
        except sqlite3.Error as e:
            print(f"❌ Error updating employee: {e}")
            return False
    
    def delete_employee(self, employee_id: int) -> bool:
        """Delete an employee"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('DELETE FROM employees WHERE employee_id = ?', (employee_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    print(f"✅ Employee with ID {employee_id} deleted successfully")
                    return True
                else:
                    print(f"❌ Employee with ID {employee_id} not found")
                    return False
                    
        except sqlite3.Error as e:
            print(f"❌ Error deleting employee: {e}")
            return False
    
    def search_employees(self, search_term: str) -> List[Employee]:
        """Search employees by name, position, or department"""
        employees = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                search_pattern = f"%{search_term}%"
                cursor.execute('''
                    SELECT * FROM employees 
                    WHERE name LIKE ? OR position LIKE ? OR department LIKE ?
                    ORDER BY name
                ''', (search_pattern, search_pattern, search_pattern))
                
                rows = cursor.fetchall()
                
                for row in rows:
                    employee = Employee(
                        employee_id=row[0],
                        name=row[1],
                        position=row[2],
                        department=row[3],
                        salary=row[4],
                        hire_date=row[5],
                        email=row[6],
                        phone=row[7]
                    )
                    employees.append(employee)
                    
        except sqlite3.Error as e:
            print(f"❌ Error searching employees: {e}")
        
        return employees
    
    def get_employees_by_department(self, department: str) -> List[Employee]:
        """Get all employees in a specific department"""
        employees = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT * FROM employees WHERE department = ? ORDER BY name', (department,))
                rows = cursor.fetchall()
                
                for row in rows:
                    employee = Employee(
                        employee_id=row[0],
                        name=row[1],
                        position=row[2],
                        department=row[3],
                        salary=row[4],
                        hire_date=row[5],
                        email=row[6],
                        phone=row[7]
                    )
                    employees.append(employee)
                    
        except sqlite3.Error as e:
            print(f"❌ Error getting employees by department: {e}")
        
        return employees
    
    def get_department_statistics(self) -> Dict[str, Any]:
        """Get statistics by department"""
        stats = {}
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT department, 
                           COUNT(*) as employee_count,
                           AVG(salary) as avg_salary,
                           MIN(salary) as min_salary,
                           MAX(salary) as max_salary
                    FROM employees 
                    GROUP BY department
                    ORDER BY employee_count DESC
                ''')
                
                rows = cursor.fetchall()
                
                for row in rows:
                    department = row[0]
                    stats[department] = {
                        'employee_count': row[1],
                        'avg_salary': round(row[2], 2),
                        'min_salary': row[3],
                        'max_salary': row[4]
                    }
                    
        except sqlite3.Error as e:
            print(f"❌ Error getting department statistics: {e}")
        
        return stats
    
    def export_employees_to_csv(self, filename: str = "data/employees_export.csv") -> bool:
        """Export all employees to CSV file"""
        try:
            import csv
            
            employees = self.get_all_employees()
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                if employees:
                    fieldnames = employees[0].to_dict().keys()
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for employee in employees:
                        writer.writerow(employee.to_dict())
                    
                    print(f"✅ Exported {len(employees)} employees to {filename}")
                    return True
                else:
                    print("❌ No employees to export")
                    return False
                    
        except Exception as e:
            print(f"❌ Error exporting to CSV: {e}")
            return False
    
    def import_employees_from_csv(self, filename: str) -> int:
        """Import employees from CSV file"""
        imported_count = 0
        try:
            import csv
            
            with open(filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    employee = Employee(
                        name=row.get('name', ''),
                        position=row.get('position', ''),
                        department=row.get('department', ''),
                        salary=float(row.get('salary', 0)),
                        hire_date=row.get('hire_date', ''),
                        email=row.get('email', ''),
                        phone=row.get('phone', '')
                    )
                    
                    if self.add_employee(employee):
                        imported_count += 1
                
                print(f"✅ Imported {imported_count} employees from {filename}")
                
        except Exception as e:
            print(f"❌ Error importing from CSV: {e}")
        
        return imported_count
