# Employee Management System

A comprehensive Python-based employee management system with SQLite database integration. This CLI application demonstrates professional Python development practices, database operations, and data processing capabilities.

## 🚀 Features

- **Complete CRUD Operations** - Create, Read, Update, Delete employees
- **Advanced Search** - Search by name, position, or department
- **Department Statistics** - Comprehensive analytics and reporting
- **Data Import/Export** - CSV import and export functionality
- **SQLite Database** - Lightweight, serverless database
- **Professional CLI Interface** - User-friendly command-line interface
- **Data Validation** - Input validation and error handling
- **Sample Data** - Pre-loaded with realistic employee data

## 🛠️ Technologies Used

- **Python 3.8+** - Core programming language
- **SQLite3** - Database operations
- **CSV Module** - Data import/export
- **Datetime** - Date handling
- **Typing** - Type hints for better code quality

## 📋 System Capabilities

### Employee Management
- Add new employees with complete information
- View all employees in organized table format
- Search employees by multiple criteria
- Update existing employee information
- Delete employees with confirmation
- View detailed employee profiles

### Data Analytics
- Department-wise employee statistics
- Salary analysis (average, min, max)
- Employee count by department
- Comprehensive reporting

### Data Operations
- Export all employees to CSV
- Import employees from CSV files
- Database backup and restore capabilities
- Data validation and error handling

## 🏃‍♂️ Getting Started

### Prerequisites
- Python 3.8 or higher
- No additional packages required (uses built-in modules)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd employee-manager-python
   ```

2. **Create data directory**
   ```bash
   mkdir -p data
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

## 📊 Sample Data

The system comes pre-loaded with sample employees:
- John Smith - Software Developer (IT)
- Sarah Johnson - Project Manager (IT)
- Mike Wilson - HR Manager (Human Resources)
- Lisa Brown - Accountant (Finance)
- David Lee - Software Developer (IT)

## 🔧 Usage Examples

### Running the Application
```bash
python main.py
```

### Menu Options
1. **Add New Employee** - Create new employee records
2. **View All Employees** - Display all employees in table format
3. **Search Employees** - Find employees by name, position, or department
4. **Update Employee** - Modify existing employee information
5. **Delete Employee** - Remove employees with confirmation
6. **Department Statistics** - View analytics by department
7. **Export to CSV** - Export all data to CSV file
8. **Import from CSV** - Import employees from CSV file
9. **View Employee Details** - Display detailed employee information

### Sample CSV Export
```csv
employee_id,name,position,department,salary,hire_date,email,phone
1,John Smith,Software Developer,IT,75000.0,2023-01-15,john.smith@company.com,555-0101
2,Sarah Johnson,Project Manager,IT,85000.0,2022-03-20,sarah.johnson@company.com,555-0102
```

## 🏗️ Project Structure

```
employee-manager-python/
├── src/
│   └── employee.py          # Employee model and database operations
├── data/
│   └── employees.db         # SQLite database (auto-created)
├── main.py                  # Main application entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🎯 Key Learning Outcomes

This project demonstrates:
- **Object-Oriented Programming** - Classes, inheritance, encapsulation
- **Database Operations** - SQLite integration, CRUD operations
- **File I/O Operations** - CSV import/export functionality
- **Error Handling** - Try-catch blocks, user input validation
- **Data Processing** - Statistics calculation, data analysis
- **CLI Development** - Interactive command-line interface
- **Professional Code Structure** - Modular design, clean architecture

## 📈 Database Schema

### Employees Table
```sql
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    position TEXT NOT NULL,
    department TEXT NOT NULL,
    salary REAL NOT NULL,
    hire_date TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Departments Table
```sql
CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    manager TEXT,
    budget REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔍 Advanced Features

### Search Functionality
- Case-insensitive search across multiple fields
- Partial matching for flexible queries
- Real-time search results

### Data Validation
- Salary validation (numeric input)
- Email format validation
- Required field validation
- Date format validation

### Error Handling
- Database connection error handling
- Input validation with user feedback
- Graceful error recovery
- Transaction rollback on errors

## 🚀 Future Enhancements

- Web-based interface (Flask/FastAPI)
- REST API endpoints
- Authentication and authorization
- Advanced reporting and analytics
- Email notifications
- Photo upload functionality
- Performance optimization
- Unit testing framework

## 📝 Development Notes

### Code Quality Features
- Type hints throughout the codebase
- Comprehensive docstrings
- Modular architecture
- Error handling best practices
- User-friendly interface design

### Performance Considerations
- Efficient database queries
- Connection pooling
- Memory optimization
- Lazy loading for large datasets

## 🎓 Educational Value

This project is perfect for demonstrating:
- **Python Fundamentals** - Variables, functions, classes, modules
- **Database Programming** - SQL operations, data persistence
- **Software Engineering** - Clean code, documentation, testing
- **Problem Solving** - Real-world application development
- **User Experience** - CLI design, error handling, user feedback

## 📝 License

This project is created for portfolio demonstration purposes.

---

**Built with ❤️ using Python and SQLite**
