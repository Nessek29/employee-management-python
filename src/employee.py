"""Employees: the rules a record must follow, and saving records in SQLite.

Nothing here prints or asks questions. That is main.py's job.
"""

import csv
import math
import re
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass, fields
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "company.db"


class EmployeeError(Exception):
    """A problem to show to the user, such as a wrong date or an email already in use."""


def clean_name(value: str) -> str:
    name = " ".join(value.split())
    if len(name) < 2:
        raise EmployeeError("Name must have at least 2 characters")
    # Letters in any language, plus the marks real names use: O'Brien, Jean-Luc, Jr.
    if not all(c.isalpha() or c in " '’-." for c in name) or not any(c.isalpha() for c in name):
        raise EmployeeError("Name can only have letters, spaces, hyphens, apostrophes and dots")
    return name


def clean_position(value: str) -> str:
    return _clean_label(value, "Position")


def clean_department(value: str) -> str:
    return _clean_label(value, "Department")


def _clean_label(value: str, label: str) -> str:
    text = " ".join(value.split())
    if len(text) < 2:
        raise EmployeeError(f"{label} must have at least 2 characters")
    return text


def clean_salary(value) -> float:
    try:
        salary = float(str(value).replace(",", "").replace("$", "").strip())
    except ValueError:
        raise EmployeeError("Salary must be a number") from None
    if not math.isfinite(salary) or salary < 0:
        raise EmployeeError("Salary must be 0 or more")
    return round(salary, 2)


def clean_hire_date(value: str) -> str:
    """An empty date means today."""
    text = value.strip()
    if not text:
        return date.today().isoformat()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text, re.ASCII):
        raise EmployeeError("Hire date must look like 2024-01-31")
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise EmployeeError("That hire date does not exist") from None


def clean_email(value: str) -> str:
    email = value.strip().lower()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+", email):
        raise EmployeeError("Email must look like name@example.com")
    return email


def clean_phone(value: str) -> str:
    phone = value.strip()
    if phone and not (re.fullmatch(r"[\d\s()+.\-]+", phone, re.ASCII)
                      and 7 <= sum(c.isdigit() for c in phone) <= 15):
        raise EmployeeError("Phone must have 7 to 15 digits")
    return phone


CLEANERS = {
    "name": clean_name,
    "position": clean_position,
    "department": clean_department,
    "salary": clean_salary,
    "hire_date": clean_hire_date,
    "email": clean_email,
    "phone": clean_phone,
}
COLUMNS = list(CLEANERS)


# kw_only: every value must be named, so none can land in the wrong column
@dataclass(kw_only=True)
class Employee:
    name: str
    position: str
    department: str
    salary: float
    hire_date: str = ""
    email: str = ""
    phone: str = ""
    employee_id: Optional[int] = None

    def __post_init__(self):
        for column, clean in CLEANERS.items():
            setattr(self, column, clean(getattr(self, column)))


class EmployeeManager:
    """Saves and finds employees in a SQLite database."""

    def __init__(self, db_path=DEFAULT_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    position TEXT NOT NULL,
                    department TEXT NOT NULL,
                    salary REAL NOT NULL CHECK (salary >= 0),
                    hire_date TEXT NOT NULL,
                    email TEXT UNIQUE,
                    phone TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        return db

    def _find(self, rest: str = "", values: tuple = ()) -> List[Employee]:
        with closing(self._connect()) as db:
            rows = db.execute(f"SELECT employee_id, {', '.join(COLUMNS)} FROM employees {rest}", values)
            return [Employee(**{key: row[key] if row[key] is not None else "" for key in row.keys()})
                    for row in rows]

    @staticmethod
    def _values(employee: Employee) -> tuple:
        # No email is saved as NULL. SQLite allows many NULLs in a UNIQUE column, but only one "".
        return tuple(getattr(employee, column) or None if column in ("email", "phone")
                     else getattr(employee, column) for column in COLUMNS)

    def _save(self, sql: str, values: tuple, email: str) -> sqlite3.Cursor:
        try:
            with closing(self._connect()) as db, db:
                return db.execute(sql, values)
        except sqlite3.IntegrityError:
            raise EmployeeError(f"Another employee already uses {email}") from None

    def add(self, employee: Employee) -> int:
        """Save a new employee and return their ID."""
        marks = ", ".join("?" for _ in COLUMNS)
        cursor = self._save(f"INSERT INTO employees ({', '.join(COLUMNS)}) VALUES ({marks})",
                            self._values(employee), employee.email)
        employee.employee_id = cursor.lastrowid
        return cursor.lastrowid

    def get(self, employee_id: int) -> Optional[Employee]:
        found = self._find("WHERE employee_id = ?", (employee_id,))
        return found[0] if found else None

    def all(self) -> List[Employee]:
        return self._find("ORDER BY name COLLATE NOCASE")

    def update(self, employee: Employee) -> bool:
        changes = ", ".join(f"{column} = ?" for column in COLUMNS)
        cursor = self._save(f"UPDATE employees SET {changes} WHERE employee_id = ?",
                            (*self._values(employee), employee.employee_id), employee.email)
        return cursor.rowcount > 0

    def delete(self, employee_id: int) -> bool:
        with closing(self._connect()) as db, db:
            return db.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,)).rowcount > 0

    def search(self, term: str) -> List[Employee]:
        """Search names, positions and departments."""
        # % and _ mean "anything" in LIKE, so mark them as plain characters
        escaped = re.sub(r"([\\%_])", r"\\\1", term.strip())
        where = " OR ".join(f"{column} LIKE ? ESCAPE '\\'" for column in ("name", "position", "department"))
        return self._find(f"WHERE {where} ORDER BY name COLLATE NOCASE", (f"%{escaped}%",) * 3)

    def department_statistics(self) -> List[Dict]:
        with closing(self._connect()) as db:
            rows = db.execute("""
                SELECT department, COUNT(*) AS employees, AVG(salary) AS average,
                       MIN(salary) AS lowest, MAX(salary) AS highest
                FROM employees
                GROUP BY department COLLATE NOCASE
                ORDER BY employees DESC, department
            """)
            return [dict(row) for row in rows]

    def export_csv(self, filename) -> int:
        """Write everyone to a CSV file and return how many there were."""
        employees = self.all()
        try:
            with open(filename, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, [field.name for field in fields(Employee)])
                writer.writeheader()
                writer.writerows(asdict(employee) for employee in employees)
        except OSError as error:
            raise EmployeeError(f"Could not write {filename}: {error.strerror}") from None
        return len(employees)

    def import_csv(self, filename) -> Tuple[int, List[str]]:
        """Add everyone from a CSV file.

        A bad row is skipped, and the rest still go in.
        Returns how many were added and one message for each skipped row.
        """
        added, problems = 0, []
        try:
            # utf-8-sig also reads files saved by Excel
            with open(filename, newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                missing = {"name", "position", "department", "salary"} - set(reader.fieldnames or [])
                if missing:
                    raise EmployeeError(f"The file has no column for: {', '.join(sorted(missing))}")
                for row in reader:
                    try:
                        self.add(Employee(**{column: row.get(column) or "" for column in COLUMNS}))
                        added += 1
                    except EmployeeError as error:
                        problems.append(f"Line {reader.line_num}: {error}")
        except OSError as error:
            raise EmployeeError(f"Could not read {filename}: {error.strerror}") from None
        except (UnicodeDecodeError, csv.Error):
            raise EmployeeError(f"{filename} is not a CSV file this app can read "
                                f"({added} added before it stopped)") from None
        return added, problems
