import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from datetime import date
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import main
from src.employee import Employee, EmployeeError, EmployeeManager


def person(**changes):
    return Employee(**{"name": "Ana Lopez", "position": "Analyst", "department": "IT", "salary": 60000,
                       "hire_date": "2024-02-29", **changes})


class TempDatabase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.manager = EmployeeManager(self.folder / "new" / "test.db")


class RulesTest(unittest.TestCase):
    def test_accepts_real_names(self):
        for name in ("O'Brien", "Jean-Luc Picard", "Zoë", "Robert Downey Jr.", "李 小龙"):
            self.assertEqual(person(name=name).name, name)

    def test_rejects_bad_values(self):
        for bad in ({"name": "A"}, {"name": "R2D2"}, {"name": "--"}, {"position": " "}, {"department": ""},
                    {"salary": -1}, {"salary": "nan"}, {"salary": "inf"}, {"salary": "lots"},
                    {"hire_date": "23-09-2024"}, {"hire_date": "2023-02-29"}, {"hire_date": "20240131"},
                    {"email": "a@b"}, {"email": "a b@c.com"}, {"phone": "12"}, {"phone": "call me"}):
            with self.subTest(bad), self.assertRaises(EmployeeError):
                person(**bad)

    def test_tidies_values(self):
        employee = person(name="  Ana   Lopez ", salary="$60,000.50", hire_date="", email="ANA@Example.com")
        self.assertEqual(employee.name, "Ana Lopez")
        self.assertEqual(employee.salary, 60000.5)
        self.assertEqual(employee.hire_date, date.today().isoformat())
        self.assertEqual(employee.email, "ana@example.com")

    def test_values_must_be_named(self):
        with self.assertRaises(TypeError):
            Employee("John Smith", "Developer", "IT", 75000)


class DatabaseTest(TempDatabase):
    def test_saves_every_value_in_the_right_column(self):
        employee = person(email="ana@example.com", phone="613-555-0100")
        employee_id = self.manager.add(employee)
        self.assertEqual(self.manager.get(employee_id), employee)

    def test_many_employees_can_have_no_email(self):
        self.manager.add(person())
        self.manager.add(person(name="Ben Okafor"))
        self.assertEqual([e.email for e in self.manager.all()], ["", ""])

    def test_an_email_can_only_be_used_once(self):
        self.manager.add(person(email="ana@example.com"))
        with self.assertRaisesRegex(EmployeeError, "already uses ana@example.com"):
            self.manager.add(person(email="ANA@example.com"))
        other = person(name="Ben Okafor")
        self.manager.add(other)
        with self.assertRaises(EmployeeError):
            self.manager.update(replace(other, email="ana@example.com"))

    def test_updates_and_deletes(self):
        employee = person()
        self.manager.add(employee)
        self.assertTrue(self.manager.update(replace(employee, salary=1)))
        self.assertEqual(self.manager.get(employee.employee_id).salary, 1)
        self.assertTrue(self.manager.delete(employee.employee_id))
        self.assertFalse(self.manager.delete(employee.employee_id))
        self.assertFalse(self.manager.update(employee))
        self.assertIsNone(self.manager.get(employee.employee_id))

    def test_searches(self):
        self.manager.add(person())
        self.manager.add(person(name="Ben Okafor", position="100% Remote"))
        self.assertEqual([e.name for e in self.manager.search("ANA")], ["Ana Lopez"])
        self.assertEqual([e.name for e in self.manager.search("%")], ["Ben Okafor"])
        self.assertEqual(self.manager.search("_"), [])
        self.assertEqual(self.manager.search("' OR 1=1 --"), [])

    def test_statistics(self):
        self.manager.add(person(salary=100))
        self.manager.add(person(salary=300, department="it"))
        self.manager.add(person(salary=50, department="Finance"))
        first, second = self.manager.department_statistics()
        self.assertEqual((first["employees"], first["average"], first["lowest"], first["highest"]),
                         (2, 200, 100, 300))
        self.assertEqual(second["department"], "Finance")


class CsvTest(TempDatabase):
    def test_exports_and_imports_the_same_people(self):
        self.manager.add(person(name="Zoë O'Brien", position='Lead, "Ops"', email="zoe@example.com"))
        self.assertEqual(self.manager.export_csv(self.folder / "out.csv"), 1)
        copy = EmployeeManager(self.folder / "copy.db")
        self.assertEqual(copy.import_csv(self.folder / "out.csv"), (1, []))
        self.assertEqual(copy.all(), self.manager.all())

    def test_a_bad_row_does_not_stop_the_rest(self):
        file = self.folder / "in.csv"
        file.write_text("name,position,department,salary\nAna Lopez,Analyst,IT,60000\n"
                        "Bad Row,Analyst,IT,lots\nShort\nBen Okafor,Analyst,IT,50000\n", encoding="utf-8-sig")
        added, problems = self.manager.import_csv(file)
        self.assertEqual(added, 2)
        self.assertEqual(problems[0], "Line 3: Salary must be a number")
        self.assertEqual(len(problems), 2)

    def test_explains_files_it_cannot_use(self):
        (self.folder / "wrong.csv").write_text("a,b\n1,2\n")
        (self.folder / "binary.csv").write_bytes(b"\xff\xfe\x00\x01")
        for name, message in (("missing.csv", "Could not read"), ("wrong.csv", "no column for"),
                              ("binary.csv", "not a CSV file")):
            with self.subTest(name), self.assertRaisesRegex(EmployeeError, message):
                self.manager.import_csv(self.folder / name)


class MenuTest(TempDatabase):
    def play(self, *answers):
        screen = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(screen):
            main.run(self.manager)
        return screen.getvalue()

    def test_adds_after_correcting_mistakes(self):
        screen = self.play("1", "R2D2", "Ana Lopez", "Analyst", "IT", "lots", "60000", "2024-01-31", "", "", "0")
        self.assertIn("Salary must be a number", screen)
        self.assertIn("Added Ana Lopez with ID 1", screen)

    def test_update_checks_values_and_can_clear_them(self):
        self.manager.add(person(email="ana@example.com"))
        self.play("5", "1", "", "", "", "-5", "70000", "", "-", "", "0")
        employee = self.manager.get(1)
        self.assertEqual((employee.name, employee.salary, employee.email), ("Ana Lopez", 70000, ""))

    def test_delete_asks_first(self):
        self.manager.add(person())
        self.play("6", "1", "no", "0")
        self.assertIsNotNone(self.manager.get(1))
        self.play("6", "1", "yes", "0")
        self.assertIsNone(self.manager.get(1))

    def test_samples_are_correct_and_added_once(self):
        screen = self.play("s", "s", "2", "0")
        self.assertIn("Added 0 sample employees", screen)
        john = self.manager.search("John Smith")[0]
        self.assertEqual((john.position, john.salary), ("Software Developer", 75000))

    def test_wrong_ids_and_choices_do_not_crash(self):
        screen = self.play("4", "abc", "4", "²", "4", "9" * 30, "4", "", "x", "3", "", "7", "0")
        self.assertIn("There is no employee with ID abc", screen)
        self.assertIn("Please choose something from the menu", screen)


if __name__ == "__main__":
    unittest.main()
