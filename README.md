# Employee Management System

A command-line app for keeping employee records, written in Python with a SQLite database. It uses only Python's standard library, so there is nothing to install.

```
ID  Name           Position            Department           Salary  Hired
--  -------------  ------------------  ---------------  ----------  ----------
 5  David Lee      Software Developer  IT               $78,000.00  2022-11-15
 1  John Smith     Software Developer  IT               $75,000.00  2023-01-15
 4  Lisa Brown     Accountant          Finance          $65,000.00  2023-02-01
```

## Features

- Add, view, update and delete employees
- Search by name, position or department
- Salary statistics for each department
- Export to CSV, and import from CSV with a message for every row that was skipped

## Run it

You need Python 3.10 or newer.

```bash
python main.py
```

Choose `s` in the menu to add five sample employees. Records are saved in `data/company.db`, which git ignores. To use another file, run `python main.py --db path/to/file.db`.

## Test it

```bash
python -m unittest
```

## How it is built

| File | Job |
| --- | --- |
| `src/employee.py` | The rules for a record, and everything that touches the database |
| `main.py` | The menu, the questions and the tables |
| `tests/` | Tests for the rules, the database, CSV files and the menu |

- **There is one set of rules.** Adding, updating and importing all use the same checks, so no route lets a wrong value in.
- **Every value is named** when a record is made. An early version matched values by position and saved job titles as names.
- **SQL and user input are kept apart** with parameters, so a search can't change the query.
- **One bad row doesn't stop an import.** The good rows go in, and the app lists the line numbers of the others.

This is a single-user learning project. It has no login, and the database file is not encrypted.
