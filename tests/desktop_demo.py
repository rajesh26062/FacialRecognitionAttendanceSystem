"""Opt-in real Tk + local MySQL checks. Each run adds synthetic rows only."""
import csv
import os
from pathlib import Path
import tempfile

import cv2
import numpy as np
import app_paths
import runpy
import secrets
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

from database import connect_db
import local_mysql
from databaseTest import main as ping_database
from tests.mac_window import save_window


def capture(window, name):
    window.update()
    if os.environ.get("DEMO_SCREENSHOTS") == "1":
        save_window(window, name)


def fill(fields, values):
    for field, value in zip(fields, values, strict=True):
        field.set(value)


class DesktopDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Run the actual entry point and drive the native event queue from the tests.
        with patch.object(tk.Tk, "mainloop"):
            entry = runpy.run_path(str(app_paths.ROOT / "login.py"), run_name="__main__")
        cls.root = entry["root"]
        cls.addClassCleanup(cls.root.destroy)
        cls.screen = entry["app"]
        for name, result in [("showerror", None), ("showinfo", None), ("askyesno", True)]:
            dialog = patch("tkinter.messagebox." + name, return_value=result)
            setattr(cls, name, dialog.start())
            cls.addClassCleanup(dialog.stop)
        cls.email = "demo-" + secrets.token_hex(5) + "@example.invalid"
        cls.password = secrets.token_hex(18)
        cls.answer = secrets.token_hex(10)
        cls.student_id = str(secrets.randbelow(900000000) + 100000000)
        cls.root.update()

    def setUp(self):
        self.showerror.reset_mock()
        self.showinfo.reset_mock()

    def test_00_real_database(self):
        ping_database()
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT VERSION(), CURRENT_USER(), DATABASE()")
            version, user, schema = cur.fetchone()
            self.assertTrue(version.startswith("8.4."))
            self.assertEqual(user, "attendance_demo_app@127.0.0.1")
            self.assertEqual(schema, "attendance_demo")
            cur.execute("SHOW GRANTS")
            grants = [row[0] for row in cur.fetchall()]
            self.assertEqual(len(grants), 2)
            self.assertTrue(any(g.startswith("GRANT USAGE ON *.*") for g in grants))
            self.assertTrue(any(g.startswith(f"GRANT SELECT, INSERT, UPDATE, DELETE ON {local_mysql.SCHEMA} ")
                                for g in grants))

    def test_01_login_window(self):
        capture(self.root, "login")
        self.assertTrue(self.screen.txtpwd.cget("show"))
        self.screen.login()
        self.showerror.assert_called_once()

    def test_02_registration(self):
        self.screen.reg()
        reg = self.screen.app
        capture(reg.root, "register")
        fields = [reg.var_fname, reg.var_lname, reg.var_email, reg.var_cnum, reg.var_ssq,
                  reg.var_sa, reg.var_pwd, reg.var_cpwd, reg.var_check]
        fill(fields, ["Demo", "Teacher", self.email, "0000000000", "Favorite Book",
                      self.answer, self.password, "", 1])
        reg.reg()
        self.showerror.assert_called_once()
        reg.var_cpwd.set(self.password)
        reg.var_check.set(0)
        reg.reg()
        self.assertIn("synthetic", self.showerror.call_args.args[1])
        self.showerror.reset_mock()
        reg.var_check.set(1)
        reg.reg()
        self.showinfo.assert_called_once()
        reg.var_sa.set(self.answer)
        reg.var_pwd.set(self.password)
        reg.var_cpwd.set(self.password)
        reg.reg()
        self.showerror.assert_called_once()
        reg.root.destroy()

    def test_03_invalid_login_and_reset(self):
        ui = self.screen
        ui.txtuser.insert(0, self.email)
        ui.txtpwd.insert(0, secrets.token_hex(12))
        ui.login()
        self.showerror.assert_called_once()
        ui.forget_pwd()
        ui.var_ssq.set("Favorite Book")
        ui.var_pwd.set(self.password + "X")
        ui.var_sa.set(secrets.token_hex(8))
        ui.reset_pass()
        self.assertEqual(self.showerror.call_count, 2)
        ui.var_sa.set(self.answer)
        ui.reset_pass()
        self.showinfo.assert_called_once()
        ui.txtpwd.insert(0, self.password)
        ui.login()
        self.assertEqual(self.showerror.call_count, 3)

    def test_04_dashboard(self):
        self.screen.txtpwd.insert(0, self.password + "X")
        self.screen.login()
        self.showerror.assert_not_called()
        type(self).dashboard = self.screen.app
        capture(self.dashboard.root, "dashboard")
        self.assertTrue(self.dashboard.root.winfo_viewable())

    def test_05_student(self):
        self.dashboard.student_pannels()
        student = self.dashboard.app
        self.addCleanup(student.root.destroy)
        student.var_searchTX.set("Name")
        student.var_search.set("Demo Student A")
        student.search_data()
        self.assertEqual(len(student.student_table.get_children()), 1)
        item, = student.student_table.get_children()
        if os.environ.get("DEMO_SCREENSHOTS") == "1":
            expected = ("1", "Demo Student A", "Computing", "Demo Course", "2026", "1",
                        "A", "", "", "", "", "D01", "a@example.invalid", "Demo Teacher", "No")
            if tuple(student.student_table.set(item, k) for k in student.student_table["columns"]) != expected:
                self.fail("Unexpected screenshot fixture")
        capture(student.root, "student")
        student.var_search.set("No match '")
        student.search_data()
        self.assertFalse(student.student_table.get_children())
        student.reset_data()
        student.add_data()
        self.showerror.assert_called_once()
        fill(student.fields(), [self.student_id, "QA Sample", "Computing", "BCA", "1st Year",
                                "1st Semester", "Morning", "Other", "01/01/2000", "0000000000",
                                "Test", self.student_id, "qa@example.invalid", "Demo", "Without Image"])
        student.add_data()
        self.showinfo.assert_called_once()
        student.var_std_name.set("QA Updated")
        student.update_data()
        student.var_searchTX.set("Roll No.")
        student.var_search.set(self.student_id)
        student.search_data()
        item, = student.student_table.get_children()
        self.assertEqual(student.student_table.set(item, "Name"), "QA Updated")

        table = student.student_table
        self.assertEqual(table.heading("Mob-No", "text"), "Phone Number")
        student.reset_data()
        table.selection_set(item)
        student.root.update()
        self.assertEqual(student.var_std_name.get(), "QA Updated")
        self.assertEqual(student.var_mob.get(), "0000000000")

    def test_06_attendance(self):
        self.dashboard.attendance_pannel()
        att = self.dashboard.app
        self.addCleanup(att.root.destroy)
        att.root.update()
        self.assertGreaterEqual(len(att.attendanceReport.get_children()), 2)
        if os.environ.get("DEMO_SCREENSHOTS") == "1":
            table = att.attendanceReport
            expected = {("1", "D01", "Demo Student A", "09:00:00", "01/01/2026", "Present"),
                        ("2", "D02", "Demo Student B", "09:00:00", "01/01/2026", "Absent")}
            for item in table.get_children():
                if tuple(table.set(item, key) for key in table["columns"]) not in expected:
                    table.detach(item)
            self.assertEqual(len(table.get_children()), 2)
            capture(att.root, "attendance")
            att.fetch_data()
        fill(att.fields(), [self.student_id, self.student_id, "QA Updated", "09:00:00",
                            "31/02/2026", "Present"])
        att.action()
        self.showerror.assert_called_once()
        for day in ("01/01/2026", "02/01/2026"):
            att.var_date.set(day)
            att.action()
        self.assertEqual(self.showinfo.call_count, 2)
        att.action()
        self.assertEqual(self.showerror.call_count, 2)
        att.var_attend.set("Absent")
        att.update_data()
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT std_attendance FROM stdattendance WHERE std_id=%s ORDER BY std_date",
                        (self.student_id,))
            self.assertEqual(cur.fetchall(), [("Present",), ("Absent",)])
        with patch("tkinter.messagebox.askyesno", return_value=False):
            att.delete_data()
        self.assertEqual(self.showinfo.call_count, 3)
        table = att.attendanceReport
        matches = [row for row in table.get_children() if table.set(row, "ID") == self.student_id]
        self.assertEqual(len(matches), 2)
        for row in matches:
            table.selection_set(row)
            att.root.update()
            self.assertEqual(att.var_date.get(), table.set(row, "Date"))
            self.assertEqual(att.var_attend.get(), table.set(row, "Attend"))
        att.root.geometry("860x400")
        att.root.update()
        canvas, = [w for w in att.root.winfo_children() if isinstance(w, tk.Canvas)]
        for axis in ("x", "y"):
            bar, = [w for w in att.root.winfo_children() if isinstance(w, ttk.Scrollbar)
                    and str(w.cget("orient")) == ("horizontal" if axis == "x" else "vertical")]
            self.assertTrue(bar.winfo_ismapped())
            view = getattr(canvas, axis + "view")
            for position in (1, 0):
                bar.tk.call(bar.cget("command"), "moveto", position)
                att.root.update()
                self.assertAlmostEqual(view()[position], position)

    def test_07_recognition_panel(self):
        self.dashboard.face_rec()
        self.dashboard.app.root.update()
        self.assertTrue(self.dashboard.app.root.winfo_viewable())
        self.dashboard.app.root.destroy()
        self.dashboard.train_pannels()
        self.dashboard.app.root.update()
        self.assertTrue(self.dashboard.app.root.winfo_viewable())
        self.dashboard.app.root.destroy()

    def test_08_simulated_capture_real_lbph_and_csv(self):
        self.dashboard.train_pannels()
        train = self.dashboard.app
        self.addCleanup(train.root.destroy)
        self.dashboard.face_rec()
        recognition = self.dashboard.app
        self.addCleanup(recognition.root.destroy)
        self.dashboard.attendance_pannel()
        attendance = self.dashboard.app
        self.addCleanup(attendance.root.destroy)
        # Only temporary files created in this private test directory are cleaned up.
        with tempfile.TemporaryDirectory(dir=app_paths.runtime_dir()) as tmp:
            directory = Path(tmp)
            image = np.random.default_rng(42).integers(0, 256, (200, 200), dtype=np.uint8)
            fixture = str(directory / "student.1.0.jpg")
            from camera import face_crop
            self.assertTrue(cv2.imwrite(fixture, face_crop(image)))
            frame = cv2.imread(fixture)
            export = directory / "session.csv"
            with (patch.object(app_paths, "dataset_dir", return_value=directory),
                  patch.object(app_paths, "MODEL", directory / "pattern.xml"),
                  patch.object(app_paths, "ATTENDANCE", export),
                  patch("camera.open_device") as camera, patch("cv2.CascadeClassifier") as detector,
                  patch("camera.Preview") as preview):
                preview.return_value.__enter__.return_value.show.return_value = 13
                camera.return_value.read.return_value = (True, frame)
                detector.return_value.detectMultiScale.return_value = [(0, 0, 200, 200)]
                train.train_classifier()
                recognition.face_recog()
                recognition.face_recog()
                self.assertEqual(camera.return_value.release.call_count, 2)
            with export.open(newline="") as file:
                rows = list(csv.reader(file))
            self.assertEqual(len(rows), len({r[0] for r in rows}))
            statuses = {row[0]: row[5] for row in rows}
            self.assertEqual(statuses["1"], "Present")
            self.assertEqual(statuses["2"], "Absent")
            with patch("attendance.filedialog.askopenfilename", return_value=str(export)):
                attendance.importCsv()
            self.assertEqual(attendance.rows, rows)
            copy = directory / "export.csv"
            with patch("attendance.filedialog.asksaveasfilename", return_value=str(copy)):
                attendance.exportCsv()
            self.assertEqual(copy.read_bytes(), export.read_bytes())
            self.showerror.assert_not_called()

    def test_09_logout(self):
        self.dashboard.Close()
        self.assertFalse(self.dashboard.root.winfo_exists())



if __name__ == "__main__":
    if any(k.startswith("DB_") for k in os.environ) or local_mysql.setup_demo.demo_settings()["port"] != 3307:
        raise SystemExit("Use the private demo config only")
    with local_mysql.running():
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT @@datadir")
            if Path(cur.fetchone()[0]) != local_mysql.DATA:
                raise SystemExit("Wrong data directory")
        unittest.main(verbosity=2)
