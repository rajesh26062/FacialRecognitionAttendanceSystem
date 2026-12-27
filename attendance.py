from ui_helpers import section, panel, toolbar, bind_record_table
import app_paths
from tkinter import *
from tkinter import ttk
from database import connect_db
from tkinter import messagebox
from datetime import datetime
import csv
from tkinter import filedialog

from mysql.connector import Error as DatabaseError


class Attendance:

    def __init__(self, root):
        self.rows = []
        self.root = root
        body = panel(self.root)
        self.root.title("Attendance records")

        # -----------Variables-------------------
        self.var_id = StringVar()
        self.var_roll = StringVar()
        self.var_name = StringVar()
        self.var_dep = StringVar()
        self.var_time = StringVar()
        self.var_date = StringVar()
        self.var_attend = StringVar()

        bg_img = section(body, "Attendance", "CSV preview on the left. Saved records on the right. Dates use DD/MM/YYYY.")
        main_frame = Frame(bg_img, bd=2, bg="white")  # bd mean border
        main_frame.place(x=0, y=16, width=1300, height=480)

        # Left Label Frame
        left_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Student",
                                font=("verdana", 12, "bold"), fg="navyblue")
        left_frame.place(x=10, y=10, width=660, height=445)

        # ==================================Text boxes and Combo Boxes====================

        # Student id
        studentId_label = Label(left_frame, text="Student ID:", font=("verdana", 12, "bold"), fg="navyblue",
                                bg="white")
        studentId_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)

        studentId_entry = ttk.Entry(left_frame, textvariable=self.var_id, width=15, font=("verdana", 12, "bold"))
        studentId_entry.grid(row=0, column=1, padx=5, pady=5, sticky=W)

        # Student Roll
        student_roll_label = Label(left_frame, text="Roll Number:", font=("verdana", 12, "bold"), fg="navyblue",
                                   bg="white")
        student_roll_label.grid(row=0, column=2, padx=5, pady=5, sticky=W)

        student_roll_entry = ttk.Entry(left_frame, textvariable=self.var_roll, width=15, font=("verdana", 12, "bold"))
        student_roll_entry.grid(row=0, column=3, padx=5, pady=5, sticky=W)

        # Studnet Name
        student_name_label = Label(left_frame, text="Student Name:", font=("verdana", 12, "bold"), fg="navyblue",
                                   bg="white")
        student_name_label.grid(row=1, column=0, padx=5, pady=5, sticky=W)

        student_name_entry = ttk.Entry(left_frame, textvariable=self.var_name, width=15, font=("verdana", 12, "bold"))
        student_name_entry.grid(row=1, column=1, padx=5, pady=5, sticky=W)

        # Department
        # dep_label = Label(left_frame,text="Department:",font=("verdana",12,"bold"),fg="navyblue",bg="white")
        # dep_label.grid(row=1,column=2,padx=5,pady=5,sticky=W)

        # dep_entry = ttk.Entry(left_frame,textvariable=self.var_dep,width=15,font=("verdana",12,"bold"))
        # dep_entry.grid(row=1,column=3,padx=5,pady=5,sticky=W)

        # time
        time_label = Label(left_frame, text="Time:", font=("verdana", 12, "bold"), fg="navyblue", bg="white")
        time_label.grid(row=1, column=2, padx=5, pady=5, sticky=W)

        time_entry = ttk.Entry(left_frame, textvariable=self.var_time, width=15, font=("verdana", 12, "bold"))
        time_entry.grid(row=1, column=3, padx=5, pady=5, sticky=W)

        # Date
        date_label = Label(left_frame, text="Date:", font=("verdana", 12, "bold"), fg="navyblue", bg="white")
        date_label.grid(row=2, column=0, padx=5, pady=5, sticky=W)

        date_entry = ttk.Entry(left_frame, textvariable=self.var_date, width=15, font=("verdana", 12, "bold"))
        date_entry.grid(row=2, column=1, padx=5, pady=5, sticky=W)

        # Attendance
        student_attend_label = Label(left_frame, text="Status:", font=("verdana", 12, "bold"), fg="navyblue",
                                     bg="white")
        student_attend_label.grid(row=2, column=2, padx=5, pady=5, sticky=W)

        attend_combo = ttk.Combobox(left_frame, textvariable=self.var_attend, width=13, font=("verdana", 12, "bold"),
                                    state="readonly")
        attend_combo["values"] = ("Present", "Absent")
        attend_combo.current(0)
        attend_combo.grid(row=2, column=3, padx=5, pady=5, sticky=W)

        # ===============================Table Sql Data View==========================
        table_frame = Frame(left_frame, bd=2, bg="white", relief=RIDGE)
        table_frame.place(x=10, y=115, width=635, height=250)

        # scroll bar
        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        # create table
        self.attendanceReport_left = ttk.Treeview(table_frame, selectmode="browse",
                                                  column=("ID", "Roll_No", "Name", "Time", "Date", "Attend"),
                                                  xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.attendanceReport_left.xview)
        scroll_y.config(command=self.attendanceReport_left.yview)

        self.attendanceReport_left.heading("ID", text="ID")
        self.attendanceReport_left.heading("Roll_No", text="Roll No.")
        self.attendanceReport_left.heading("Name", text="Name")
        self.attendanceReport_left.heading("Time", text="Time")
        self.attendanceReport_left.heading("Date", text="Date")
        self.attendanceReport_left.heading("Attend", text="Attendance")
        self.attendanceReport_left["show"] = "headings"

        # Set Width of Colums
        self.attendanceReport_left.column("ID", width=100)
        self.attendanceReport_left.column("Roll_No", width=100)
        self.attendanceReport_left.column("Name", width=220)
        self.attendanceReport_left.column("Time", width=100)
        self.attendanceReport_left.column("Date", width=100)
        self.attendanceReport_left.column("Attend", width=100)

        self.attendanceReport_left.pack(fill=BOTH, expand=1)
        bind_record_table(self.attendanceReport_left, self.get_cursor_left)

        # =========================button section========================

        # Button Frame
        btn_frame = Frame(left_frame, bg="white", relief=RIDGE)
        btn_frame.place(x=10, y=375, width=635, height=40)

        toolbar(btn_frame, [("Import CSV", self.importCsv), ("Export CSV", self.exportCsv),
                            ("Save row", self.action), ("Reset", self.reset_data)])

        # Right section=======================================================

        # Right Label Frame
        right_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Details",
                                 font=("verdana", 12, "bold"), fg="navyblue")
        right_frame.place(x=680, y=10, width=590, height=445)

        # -----------------------------Table Frame-------------------------------------------------
        # Table Frame
        # Searching System in Right Label Frame
        table_frame = Frame(right_frame, bd=2, bg="white", relief=RIDGE)
        table_frame.place(x=10, y=60, width=560, height=345)

        # scroll bar
        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        # create table
        self.attendanceReport = ttk.Treeview(table_frame, selectmode="browse", column=("ID", "Roll_No", "Name", "Time", "Date", "Attend"),
                                             xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.attendanceReport.xview)
        scroll_y.config(command=self.attendanceReport.yview)

        self.attendanceReport.heading("ID", text="ID")
        self.attendanceReport.heading("Roll_No", text="Roll No.")
        self.attendanceReport.heading("Name", text="Name")
        self.attendanceReport.heading("Time", text="Time")
        self.attendanceReport.heading("Date", text="Date")
        self.attendanceReport.heading("Attend", text="Attendance")
        self.attendanceReport["show"] = "headings"

        # Set Width of Colums
        self.attendanceReport.column("ID", width=90)
        self.attendanceReport.column("Roll_No", width=100)
        self.attendanceReport.column("Name", width=220)
        self.attendanceReport.column("Time", width=75)
        self.attendanceReport.column("Date", width=105)
        self.attendanceReport.column("Attend", width=120)

        self.attendanceReport.pack(fill=BOTH, expand=1)
        bind_record_table(self.attendanceReport, self.get_cursor_right)
        self.fetch_data()
        # =================================update for mysql button================
        # Update button
        del_btn = ttk.Button(right_frame, command=self.update_data, text='Update', width=12)
        del_btn.grid(row=0, column=1, padx=6, pady=10, sticky=W)
        # delete button
        del_btn = ttk.Button(right_frame, command=self.delete_data, text='Delete', width=12)
        del_btn.grid(row=0, column=2, padx=6, pady=10, sticky=W)

    # ===============================update function for mysql database=================
    def update_data(self):
        self.save_row(True)

    def action(self):
        self.save_row(False)

    def save_row(self, update):
        values = [v.get().strip() for v in self.fields()]
        try:
            if not all(values) or values[-1] not in ("Present", "Absent"):
                raise ValueError
            if datetime.strptime(values[3], "%H:%M:%S").strftime("%H:%M:%S") != values[3]:
                raise ValueError
            if datetime.strptime(values[4], "%d/%m/%Y").strftime("%d/%m/%Y") != values[4]:
                raise ValueError
        except ValueError:
            return messagebox.showerror("Error", "Complete all fields using HH:MM:SS and DD/MM/YYYY.", parent=self.root)
        if update and not messagebox.askyesno("Update", "Update this student on the entered date?", parent=self.root):
            return
        try:
            with connect_db() as db, db.cursor() as cur:
                if update:
                    cur.execute("UPDATE stdattendance SET std_roll_no=%s,std_name=%s,std_time=%s,"
                                "std_attendance=%s WHERE std_id=%s AND std_date=%s",
                                (values[1], values[2], values[3], values[5], values[0], values[4]))
                    if not cur.rowcount:
                        return messagebox.showerror("Error", "No matching changes for this student and date.", parent=self.root)
                else:
                    cur.execute("INSERT INTO stdattendance VALUES(%s,%s,%s,%s,%s,%s)", values)
                db.commit()
        except DatabaseError:
            return messagebox.showerror("Error", "Could not save. Check for a duplicate student and date.", parent=self.root)
        self.fetch_data()
        messagebox.showinfo("Success", "Attendance saved.", parent=self.root)

    def delete_data(self):
        key = (self.var_id.get(), self.var_date.get())
        if not all(key):
            return messagebox.showerror("Error", "Student ID and date are required.", parent=self.root)
        if messagebox.askyesno("Delete", "Delete attendance for this ID and date only?", parent=self.root):
            with connect_db() as db, db.cursor() as cur:
                cur.execute("DELETE FROM stdattendance WHERE std_id=%s AND std_date=%s", key)
                db.commit()
            self.fetch_data()

    def fetch_data(self):
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT * FROM stdattendance")
            rows = cur.fetchall()
        self.attendanceReport.delete(*self.attendanceReport.get_children())
        for row in rows:
            self.attendanceReport.insert("", END, values=row)

    def fields(self):
        return (self.var_id, self.var_roll, self.var_name, self.var_time, self.var_date, self.var_attend)

    def reset_data(self):
        self.var_id.set("")
        self.var_roll.set("")
        self.var_name.set("")
        self.var_time.set("")
        self.var_date.set("")
        self.var_attend.set("Status")

    # =========================Fetch Data Import data ===============

    def fetchData(self, rows):
        self.rows = rows
        self.attendanceReport_left.delete(*self.attendanceReport_left.get_children())
        for row in rows:
            self.attendanceReport_left.insert("", END, values=row)

    def importCsv(self):
        path = filedialog.askopenfilename(initialdir=app_paths.runtime_dir(), parent=self.root,
                                          filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig", newline="") as file:
                rows = [row for row in csv.reader(file, skipinitialspace=True, strict=True) if row]
            if any(len(row) != 6 for row in rows):
                raise ValueError
        except (OSError, ValueError, csv.Error):
            return messagebox.showerror("Error", "Expected six columns per row.", parent=self.root)
        self.fetchData(rows)

    def exportCsv(self):
        if not self.rows:
            return messagebox.showerror("Error", "Import a CSV first.", parent=self.root)
        path = filedialog.asksaveasfilename(initialdir=app_paths.runtime_dir(), parent=self.root,
                                            defaultextension=".csv")
        if not path:
            return
        try:
            with open(path, "x", newline="", encoding="utf-8") as file:
                csv.writer(file).writerows(self.rows)
        except OSError:
            return messagebox.showerror("Error", "Choose a new writable file.", parent=self.root)

    def populate(self, table):
        selected = table.selection()
        if len(selected) == 1:
            item = selected[0]
            for field, column in zip(self.fields(), table["columns"]):
                field.set(table.set(item, column))

    def get_cursor_left(self, event=None):
        self.populate(self.attendanceReport_left)

    def get_cursor_right(self, event=None):
        self.populate(self.attendanceReport)


if __name__ == "__main__":
    root = Tk()
    obj = Attendance(root)
    root.mainloop()
