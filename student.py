from ui_helpers import section, panel, toolbar, bind_record_table
import app_paths
import camera
import time
from tkinter import simpledialog
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from database import connect_db
import cv2
from mysql.connector import Error as DatabaseError

def single_sample(gray, detector):
    """Return one normalized face only when the detector finds exactly one."""
    faces = detector.detectMultiScale(gray, 1.3, 5)
    if len(faces) != 1:
        return None
    x, y, w, h = faces[0]
    return camera.face_crop(gray[y:y+h, x:x+w])


class Student:
    def __init__(self, root):
        self.root = root
        body = panel(self.root)
        self.root.title("Student records")

        # -----------Variables-------------------
        self.var_dep = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_semester = StringVar()
        self.var_std_id = StringVar()
        self.var_std_name = StringVar()
        self.var_div = StringVar()
        self.var_roll = StringVar()
        self.var_gender = StringVar()
        self.var_dob = StringVar()
        self.var_email = StringVar()
        self.var_mob = StringVar()
        self.var_address = StringVar()
        self.var_teacher = StringVar()

        bg_img = section(body, "Student records", "Search by exact name or roll number. Use synthetic details only.")
        main_frame = Frame(bg_img, bd=2, bg="white")  # bd mean border
        main_frame.place(x=0, y=16, width=1280, height=500)

        # Left Label Frame
        left_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Student Information",
                                font=("verdana", 10, "bold"), fg="navyblue")
        left_frame.place(x=7, y=7, width=590, height=450)

        # Current Course
        current_course_frame = LabelFrame(left_frame, bd=2, bg="white", relief=RIDGE, text="Current Course Information",
                                          font=("verdana", 10, "bold"), fg="navyblue")
        current_course_frame.place(x=10, y=5, width=560, height=120)

        # label Department
        dep_label = Label(current_course_frame, text="Department", font=("verdana", 10, "bold"), bg="white",
                          fg="navyblue")
        dep_label.grid(row=0, column=0, padx=5, pady=12)

        # combo box
        dep_combo = ttk.Combobox(current_course_frame, textvariable=self.var_dep, width=15,
                                 font=("verdana", 10, "bold"), state="readonly")
        dep_combo["values"] = (
        "Computer Science and Engineering", "Information Technology", "Data Science and AI", "Digital Art Design",
            "Business Administration", "Logistics and Supply Chain")
        dep_combo.current(0)
        dep_combo.grid(row=0, column=1, padx=5, pady=12, sticky=W)

        # -----------------------------------------------------

        # label Course
        cou_label = Label(current_course_frame, text="Course", font=("verdana", 10, "bold"), bg="white",
                          fg="navyblue")
        cou_label.grid(row=0, column=2, padx=5, pady=12)

        # combo box
        cou_combo = ttk.Combobox(current_course_frame, textvariable=self.var_course, width=15,
                                 font=("verdana", 10, "bold"), state="readonly")
        cou_combo["values"] = ("B.Tech", "M.Tech", "MCA", "BCA", "BSC", "MSC", "BBA", "MBA")
        cou_combo.current(0)
        cou_combo.grid(row=0, column=3, padx=5, pady=12, sticky=W)

        # -------------------------------------------------------------

        # label Year
        year_label = Label(current_course_frame, text="Year", font=("verdana", 10, "bold"), bg="white",
                           fg="navyblue")
        year_label.grid(row=1, column=0, padx=5, sticky=W)

        # combo box
        year_combo = ttk.Combobox(current_course_frame, textvariable=self.var_year, width=15,
                                  font=("verdana", 10, "bold"), state="readonly")
        year_combo["values"] = ("1st Year", "2nd Year", "3rd Year", "4th Year")
        year_combo.current(0)
        year_combo.grid(row=1, column=1, padx=5, pady=12, sticky=W)

        # -----------------------------------------------------------------

        # label Semester
        year_label = Label(current_course_frame, text="Semester", font=("verdana", 10, "bold"), bg="white", fg="navyblue")
        year_label.grid(row=1, column=2, padx=5, sticky=W)

        # combo box
        year_combo = ttk.Combobox(current_course_frame, textvariable=self.var_semester, width=15,
                                  font=("verdana", 10, "bold"), state="readonly")
        year_combo["values"] = ("1st Semester", "2nd Semester", "3rd Semester", "4th Semester", "5th Semester",
                               "6th Semester", "7th Semester", "8th Semester")
        year_combo.current(0)
        year_combo.grid(row=1, column=3, padx=5, pady=5, sticky=W)

        # Class Student Information
        class_Student_frame = LabelFrame(left_frame, bd=2, bg="white", relief=RIDGE, text="Student Information",
                                         font=("verdana", 10, "bold"), fg="navyblue")
        class_Student_frame.place(x=10, y=130, width=560, height=230)

        # Student id
        studentId_label = Label(class_Student_frame, text="Student ID", font=("verdana", 10, "bold"), fg="navyblue",
                                bg="white")
        studentId_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)

        studentId_entry = ttk.Entry(class_Student_frame, textvariable=self.var_std_id, width=15,
                                    font=("verdana", 10, "bold"))
        studentId_entry.grid(row=0, column=1, padx=5, pady=5, sticky=W)

        # Student name
        student_name_label = Label(class_Student_frame, text="Student Name", font=("verdana", 10, "bold"),
                                   fg="navyblue", bg="white")
        student_name_label.grid(row=0, column=2, padx=5, pady=5, sticky=W)

        student_name_entry = ttk.Entry(class_Student_frame, textvariable=self.var_std_name, width=15,
                                       font=("verdana", 10, "bold"))
        student_name_entry.grid(row=0, column=3, padx=5, pady=5, sticky=W)

        # Class Didvision
        student_div_label = Label(class_Student_frame, text="Class Division", font=("verdana", 10, "bold"), fg="navyblue",
                                  bg="white")
        student_div_label.grid(row=1, column=0, padx=5, pady=5, sticky=W)

        div_combo = ttk.Combobox(class_Student_frame, textvariable=self.var_div, width=13, font=("verdana", 10, "bold"),
                                 state="readonly")
        div_combo["values"] = ("Morning", "Afternoon")
        div_combo.current(0)
        div_combo.grid(row=1, column=1, padx=5, pady=5, sticky=W)

        # Roll No
        student_roll_label = Label(class_Student_frame, text="Roll No.", font=("verdana", 10, "bold"),
                                   fg="navyblue", bg="white")
        student_roll_label.grid(row=1, column=2, padx=5, pady=5, sticky=W)

        student_roll_entry = ttk.Entry(class_Student_frame, textvariable=self.var_roll, width=15,
                                       font=("verdana", 10, "bold"))
        student_roll_entry.grid(row=1, column=3, padx=5, pady=5, sticky=W)

        # Gender
        student_gender_label = Label(class_Student_frame, text="Gender", font=("verdana", 10, "bold"),
                                     fg="navyblue", bg="white")
        student_gender_label.grid(row=2, column=0, padx=5, pady=5, sticky=W)

        # combo box
        gender_combo = ttk.Combobox(class_Student_frame, textvariable=self.var_gender, width=13,
                                    font=("verdana", 10, "bold"), state="readonly")
        gender_combo["values"] = ("Male", "Female", "Other")
        gender_combo.current(0)
        gender_combo.grid(row=2, column=1, padx=5, pady=5, sticky=W)

        # Date of Birth
        student_dob_label = Label(class_Student_frame, text="DOB", font=("verdana", 10, "bold"), fg="navyblue",
                                  bg="white")
        student_dob_label.grid(row=2, column=2, padx=5, pady=5, sticky=W)

        student_dob_entry = ttk.Entry(class_Student_frame, textvariable=self.var_dob, width=15,
                                      font=("verdana", 10, "bold"))
        student_dob_entry.grid(row=2, column=3, padx=5, pady=5, sticky=W)

        # Email
        student_email_label = Label(class_Student_frame, text="Email:", font=("verdana", 10, "bold"), fg="navyblue",
                                    bg="white")
        student_email_label.grid(row=3, column=0, padx=5, pady=5, sticky=W)

        student_email_entry = ttk.Entry(class_Student_frame, textvariable=self.var_email, width=15,
                                        font=("verdana", 10, "bold"))
        student_email_entry.grid(row=3, column=1, padx=5, pady=5, sticky=W)

        # Phone Number
        student_mob_label = Label(class_Student_frame, text="Phone Number", font=("verdana", 10, "bold"), fg="navyblue",
                                  bg="white")
        student_mob_label.grid(row=3, column=2, padx=5, pady=5, sticky=W)

        student_mob_entry = ttk.Entry(class_Student_frame, textvariable=self.var_mob, width=15,
                                      font=("verdana", 10, "bold"))
        student_mob_entry.grid(row=3, column=3, padx=5, pady=5, sticky=W)

        # Address
        student_address_label = Label(class_Student_frame, text="Address", font=("verdana", 10, "bold"), fg="navyblue",
                                      bg="white")
        student_address_label.grid(row=4, column=0, padx=5, pady=5, sticky=W)

        student_address_entry = ttk.Entry(class_Student_frame, textvariable=self.var_address, width=15,
                                          font=("verdana", 10, "bold"))
        student_address_entry.grid(row=4, column=1, padx=5, pady=5, sticky=W)

        # Teacher Name
        student_tutor_label = Label(class_Student_frame, text="Teacher Name", font=("verdana", 10, "bold"),
                                    fg="navyblue", bg="white")
        student_tutor_label.grid(row=4, column=2, padx=5, pady=5, sticky=W)

        student_tutor_entry = ttk.Entry(class_Student_frame, textvariable=self.var_teacher, width=15,
                                        font=("verdana", 10, "bold"))
        student_tutor_entry.grid(row=4, column=3, padx=5, pady=5, sticky=W)

        # Radio Buttons
        self.var_radio1 = StringVar()
        radiobtn1 = ttk.Radiobutton(class_Student_frame, text="With Image", variable=self.var_radio1,
                                    value="With Image")
        radiobtn1.grid(row=5, column=0, padx=5, pady=5, sticky=W)

        radiobtn2 = ttk.Radiobutton(class_Student_frame, text="Without Image", variable=self.var_radio1,
                                    value="Without Image")
        radiobtn2.grid(row=5, column=1, padx=5, pady=5, sticky=W)

        # Button Frame
        btn_frame = Frame(left_frame, bg="white", relief=RIDGE)
        btn_frame.place(x=10, y=370, width=570, height=45)

        toolbar(btn_frame, [("Save", self.add_data), ("Update", self.update_data),
                            ("Delete", self.delete_data), ("Reset", self.reset_data),
                            ("Take image", self.generate_dataset)])

        # Right Label Frame
        right_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Student Details",
                                 font=("verdana", 10, "bold"), fg="navyblue")
        right_frame.place(x=620, y=8, width=660, height=450)

        # Searching System in Right Label Frame
        search_frame = LabelFrame(right_frame, bd=2, bg="white", relief=RIDGE, text="Search By",
                                  font=("verdana", 10, "bold"), fg="navyblue")
        search_frame.place(x=10, y=5, width=635, height=80)

        # Phone Number
        search_label = Label(search_frame, text="Field", font=("verdana", 10, "bold"), fg="navyblue",
                             bg="white")
        search_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)
        self.var_searchTX = StringVar()
        # combo box
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_searchTX, width=12,
                                    font=("verdana", 10, "bold"), state="readonly")
        search_combo["values"] = ("Select", "Roll No.", "Name")
        search_combo.current(0)
        search_combo.grid(row=0, column=1, padx=5, pady=5, sticky=W)

        self.var_search = StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=12, font=("verdana", 10, "bold"))
        search_entry.grid(row=0, column=2, padx=5, pady=5, sticky=W)

        search_btn = ttk.Button(search_frame, command=self.search_data, text='Search', width=10)
        search_btn.grid(row=0, column=3, padx=5, pady=10, sticky=W)

        showAll_btn = ttk.Button(search_frame, command=self.fetch_data, text='Show All', width=10)
        showAll_btn.grid(row=0, column=4, padx=5, pady=10, sticky=W)

        # -----------------------------Table Frame-------------------------------------------------
        # Table Frame
        # Searching System in Right Label Frame
        table_frame = Frame(right_frame, bd=2, bg="white", relief=RIDGE)
        table_frame.place(x=10, y=90, width=630, height=330)

        # scroll bar
        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        # create table
        self.student_table = ttk.Treeview(table_frame, selectmode="browse", column=(
        "ID", "Name", "Dep", "Course", "Year", "Sem", "Div", "Gender", "DOB", "Mob-No", "Address", "Roll-No", "Email",
        "Teacher", "Photo"), xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("ID", text="Student ID")
        self.student_table.heading("Name", text="Name")
        self.student_table.heading("Dep", text="Department")
        self.student_table.heading("Course", text="Course")
        self.student_table.heading("Year", text="Year")
        self.student_table.heading("Sem", text="Semester")
        self.student_table.heading("Div", text="Division")
        self.student_table.heading("Gender", text="Gender")
        self.student_table.heading("DOB", text="Date Of Birth")
        self.student_table.heading("Mob-No", text="Phone Number")
        self.student_table.heading("Address", text="Address")
        self.student_table.heading("Roll-No", text="RollNo")
        self.student_table.heading("Email", text="Email")
        self.student_table.heading("Teacher", text="Teacher")
        self.student_table.heading("Photo", text="Image")
        self.student_table["show"] = "headings"

        # Set Width of Colums
        self.student_table.column("ID", width=85)
        self.student_table.column("Name", width=220)
        self.student_table.column("Dep", width=185)
        self.student_table.column("Course", width=120)
        self.student_table.column("Year", width=120)
        self.student_table.column("Sem", width=120)
        self.student_table.column("Div", width=120)
        self.student_table.column("Gender", width=120)
        self.student_table.column("DOB", width=120)
        self.student_table.column("Mob-No", width=120)
        self.student_table.column("Address", width=120)
        self.student_table.column("Roll-No", width=120)
        self.student_table.column("Email", width=120)
        self.student_table.column("Teacher", width=120)
        self.student_table.column("Photo", width=120)

        self.student_table.pack(fill=BOTH, expand=1)
        bind_record_table(self.student_table, self.get_cursor)
        self.fetch_data()

    # ==================Function Decleration==============================
    def fields(self):
        return (self.var_std_id, self.var_std_name, self.var_dep, self.var_course,
                self.var_year, self.var_semester, self.var_div, self.var_gender,
                self.var_dob, self.var_mob, self.var_address, self.var_roll,
                self.var_email, self.var_teacher, self.var_radio1)

    def add_data(self):
        self.save_student(False)

    def update_data(self):
        self.save_student(True)

    def save_student(self, updating):
        values = [field.get().strip() for field in self.fields()]
        if not all(values[:-1]) or any(v.startswith("Select ") for v in values[2:6]):
            return messagebox.showerror("Error", "Complete all required fields.", parent=self.root)
        if updating and not messagebox.askyesno("Update", "Update this student?", parent=self.root):
            return
        try:
            with connect_db() as db, db.cursor() as cur:
                if updating:
                    cur.execute("SELECT 1 FROM student WHERE Student_ID=%s FOR UPDATE", values[:1])
                    if not cur.fetchone():
                        return messagebox.showerror("Error", "Student not found.", parent=self.root)
                    cur.execute("UPDATE student SET Name=%s,Department=%s,Course=%s,Year=%s,"
                                "Semester=%s,Division=%s,Gender=%s,DOB=%s,Mobile_No=%s,"
                                "Address=%s,Roll_No=%s,Email=%s,Teacher_Name=%s,PhotoSample=%s "
                                "WHERE Student_ID=%s", values[1:] + values[:1])
                else:
                    cur.execute("INSERT INTO student VALUES (" + ",".join(["%s"] * 15) + ")", values)
                db.commit()
        except DatabaseError:
            return messagebox.showerror("Error", "Could not save. Check student ID and fields.", parent=self.root)
        self.fetch_data()
        messagebox.showinfo("Success", "Student saved.", parent=self.root)

    def fetch_data(self, field=None, term=None):
        query = "SELECT * FROM student"
        params = ()
        if field:
            column = {"Name": "Name", "Roll No.": "Roll_No"}[field]
            query += f" WHERE {column}=%s"
            params = (term,)
        with connect_db() as db, db.cursor() as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
        self.student_table.delete(*self.student_table.get_children())
        for row in rows:
            self.student_table.insert("", END, values=tuple("" if v is None else v for v in row))

    def get_cursor(self, event=""):
        selected = self.student_table.selection()
        if len(selected) == 1:
            item = selected[0]
            for field, column in zip(self.fields(), self.student_table["columns"]):
                field.set(self.student_table.set(item, column))

    def delete_data(self):
        student_id = self.var_std_id.get().strip()
        if not student_id:
            return messagebox.showerror("Error", "Student ID is required.", parent=self.root)
        if not messagebox.askyesno("Delete", "Delete this student?", parent=self.root):
            return
        try:
            with connect_db() as db, db.cursor() as cur:
                cur.execute("DELETE FROM student WHERE Student_ID=%s", (student_id,))
                if not cur.rowcount:
                    return messagebox.showerror("Error", "Student not found.", parent=self.root)
                db.commit()
        except DatabaseError:
            return messagebox.showerror("Error", "Could not delete student.", parent=self.root)
        self.fetch_data()
        messagebox.showinfo("Success", "Student deleted.", parent=self.root)

    def reset_data(self):
        for field in self.fields():
            field.set("")

    def search_data(self):
        field, term = self.var_searchTX.get(), self.var_search.get().strip()
        if not term or field not in ("Name", "Roll No."):
            return messagebox.showerror("Error", "Choose a field and enter a search term.", parent=self.root)
        self.fetch_data(field, term)

    def generate_dataset(self):
        student_id = self.var_std_id.get().strip()
        if (not student_id.isascii() or not student_id.isdigit() or len(student_id) > 10
                or student_id.startswith("0") or int(student_id) > 2147483647):
            return messagebox.showerror("Error", "Choose a positive numeric student ID.")
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT 1 FROM student WHERE Student_ID=%s", (student_id,))
            if not cur.fetchone():
                return messagebox.showerror("Error", "Save the student first.")
        limit = simpledialog.askinteger(
            "Camera", "Only with consent. How many local face samples?\n"
            "OK starts capture. Esc discards this batch.",
            initialvalue=1, minvalue=1, maxvalue=100, parent=self.root)
        if limit is None:
            return
        detector = cv2.CascadeClassifier(str(app_paths.CASCADE))
        if detector.empty():
            return messagebox.showerror("Camera", "Face detector unavailable.", parent=self.root)
        samples = []
        try:
            folder = app_paths.dataset_dir()
            paths = [folder / f"student.{student_id}.{i}.jpg" for i in range(limit)]
            if any(p.exists() or p.is_symlink() for p in paths):
                raise camera.CameraError("Existing samples would be overwritten. Use a fresh student ID.")
            with camera.Preview(self.root, "Capture Images") as preview, camera.capture() as device:
                deadline = time.monotonic() + 45
                while len(samples) < limit:
                    if time.monotonic() > deadline:
                        raise camera.CameraError("Capture timed out. No samples saved.")
                    face = single_sample(camera.read_gray(device), detector)
                    key = preview.show(face, f"Face forward. {len(samples)} of {limit} collected.")
                    if key == 27:
                        return
                    if face is not None:
                        samples.append(face)
                    if key == 13 and samples:
                        break
            for path, face in zip(paths, samples):
                ok, encoded = cv2.imencode(".jpg", face)
                if not ok:
                    raise camera.CameraError("Could not encode a local sample.")
                with path.open("xb") as out:
                    out.write(encoded.tobytes())
        except camera.CameraError as exc:
            return messagebox.showerror("Camera", str(exc), parent=self.root)
        except (OSError, ValueError, cv2.error):
            return messagebox.showerror("Capture", "Check the private sample folder. Capture incomplete.", parent=self.root)
        messagebox.showinfo("Capture", f"Saved {len(samples)} samples.", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = Student(root)
    root.mainloop()
