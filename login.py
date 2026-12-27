from ui_helpers import section, panel
from mysql.connector import Error as DatabaseError
from accounts import authenticate, reset_password
import app_paths
from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
from datetime import datetime
from math import sin, cos, radians
from tkinter import messagebox
from register import Register
from database import connect_db
# --------------------------
from train import Train
from student import Student
from face_recognition import Face_Recognition
from attendance import Attendance
from ui_helpers import action_tile


class Login:
    def __init__(self, root):
        self.root = root
        self.root.title("System Login")
        self.root.geometry("1000x600")
        self.root.minsize(980, 520)
        self.root.config(bg="#021e2f")

        # Background colr
        left_lbl = Label(self.root, bg="#08A3D2", bd=0)
        left_lbl.place(x=0, y=0, relheight=1, width=600)

        right_lbl = Label(self.root, bg="#031F3C", bd=0)
        right_lbl.place(x=600, y=0, relheight=1, relwidth=1)

        # Frame
        login_frame = Frame(self.root, bg="white")
        login_frame.place(relx=.5, rely=.5, anchor=CENTER, x=75, width=770, height=500)

        title = Label(login_frame, text="LOGIN", font=("times new roman", 30, "bold"), bg="white", fg="navyblue")
        title.place(x=250, y=50)

        # variable
        self.var_ssq = StringVar()
        self.var_sa = StringVar()
        self.var_pwd = StringVar()

        email = Label(login_frame, text="Email", font=("times new roman", 18, "bold"), bg="white", fg="navyblue").place(
            x=250, y=150)
        self.txtuser = Entry(login_frame, font=("times new roman", 15), bg="#f1f5f9", fg="#10233d", insertbackground="#10233d")
        self.txtuser.place(x=250, y=180, width=350, height=35)

        pass_ = Label(login_frame, text="Password", font=("times new roman", 18, "bold"), bg="white",
                      fg="navyblue").place(x=250, y=250)
        self.txtpwd = Entry(login_frame, font=("times new roman", 15), bg="#f1f5f9", fg="#10233d", insertbackground="#10233d")
        self.txtpwd.configure(show="*")
        self.txtpwd.place(x=250, y=280, width=350, height=35)

        btn_reg = ttk.Button(login_frame, cursor='hand2', command=self.reg, text='Register an account?').place(x=250, y=330)

        btn_forgetpwd = ttk.Button(login_frame, cursor='hand2', command=self.forget_pwd, text='Forgot password?').place(x=440, y=330)

        btn_login = ttk.Button(login_frame, text='Login', command=self.login, cursor='hand2').place(x=250, y=380, width=350, height=40)

        # Clock
        now = datetime.now()
        # dd/mm/YY
        dt_string = now.strftime("%d/%m/%Y - %H:%M:%S")
        self.lbl = Label(self.root, text=dt_string, font=("times new roman", 20,), fg="white", compound=BOTTOM,
                         bg="#081923", bd=0)
        self.lbl.place(relx=.5, rely=.5, anchor=CENTER, x=-285, height=450, width=400)

        self.working()

    def clock_image(self, hr, min_, sec_):
        clock = Image.new("RGB", (400, 400), (8, 25, 35))
        draw = ImageDraw.Draw(clock)

        draw.ellipse((63, 63, 337, 337), outline="#28576a", width=2)
        for i in range(60):
            angle = radians(i * 6)
            length = 12 if i % 5 == 0 else 4
            draw.line([(200+r*sin(angle), 200-r*cos(angle)) for r in (128-length, 128)],
                      fill="#99deda", width=3 if length == 12 else 1)

        # For Clock hand ( Hour Line) Image
        # x1, y1, x2, y2
        origin = 200, 200
        draw.line((origin, 200 + 50 * sin(radians(hr)), 200 - 50 * cos(radians(hr))), fill="#DF005E", width=4)

        # For Clock hand ( Min Line) Image
        draw.line((origin, 200 + 80 * sin(radians(min_)), 200 - 80 * cos(radians(min_))), fill="white", width=3)

        # For Clock hand ( Second Line) Image
        draw.line((origin, 200 + 100 * sin(radians(sec_)), 200 - 100 * cos(radians(sec_))), fill="yellow", width=2)

        # For circle in clock
        draw.ellipse((195, 195, 210, 210), fill="#1AD5D5")

        return clock

    def working(self):
        now = datetime.now()
        clock = self.clock_image((now.hour % 12 + now.minute / 60) * 30,
                                 now.minute * 6, now.second * 6)
        self.img = ImageTk.PhotoImage(clock)
        self.lbl.config(image=self.img, text=now.strftime("%d/%m/%Y - %H:%M:%S"))
        self.lbl.after(1000, self.working)

    def reg(self):
        self.new_window = Toplevel(self.root)
        self.app = Register(self.new_window)

    #  THis function is for open login frame
    def login(self):
        email = self.txtuser.get().strip()
        password = self.txtpwd.get()
        if not email or not password:
            return messagebox.showerror("Error", "All fields are required!")
        try:
            valid = authenticate(email, password)
        except (ValueError, DatabaseError):
            return messagebox.showerror("Error", "Check the database settings and server.")
        self.txtpwd.delete(0, END)
        if not valid:
            return messagebox.showerror("Error", "Invalid email or password!")
        self.new_window = Toplevel(self.root)
        self.app = Face_Recognition_System(self.new_window)

    def reset_pass(self):
        if self.var_ssq.get() == "Select" or not self.var_sa.get() or not self.var_pwd.get():
            return messagebox.showerror("Error", "Complete all reset fields.", parent=self.root2)
        if not reset_password(self.reset_email, self.var_ssq.get(), self.var_sa.get(), self.var_pwd.get()):
            return messagebox.showerror("Error", "Check the question and answer.", parent=self.root2)
        self.var_pwd.set("")
        self.var_sa.set("")
        self.root2.destroy()
        messagebox.showinfo("Info", "Password reset. Sign in with your new password.")

    def forget_pwd(self):
        if self.txtuser.get() == "":
            messagebox.showerror("Error", "Please enter your email ID to reset the password!")
        else:
            try:
                with connect_db() as conn, conn.cursor() as cur:
                    cur.execute("SELECT 1 FROM regteach WHERE email=%s AND s_ans IS NOT NULL",
                                (self.txtuser.get().strip(),))
                    row = cur.fetchone()
            except (DatabaseError, ValueError):
                return messagebox.showerror("Error", "Check the database settings and server.")
            if row is None:
                messagebox.showerror("Error", "Please enter a valid email ID!")
            else:
                self.reset_email = self.txtuser.get().strip()
                self.var_sa.set("")
                self.var_pwd.set("")
                self.root2 = Toplevel(self.root)
                self.root2.title("Forgot Password")
                self.root2.geometry("350x450+80+120")
                l = Label(self.root2, text="Forgot Password", font=("times new roman", 25, "bold"), fg="#fff",
                          bg="#002B53")
                l.place(x=0, y=10, relwidth=1)
                # -------------------fields-------------------
                # label1
                ssq = lb1 = Label(self.root2, text="Select a security question:", font=("times new roman", 15, "bold"),
                                  fg="#002B53", bg="#F2F2F2")
                ssq.place(x=45, y=80)

                # Combo Box1
                self.combo_security = ttk.Combobox(self.root2, textvariable=self.var_ssq,
                                                   font=("times new roman", 15, "bold"), state="readonly")
                self.combo_security["values"] = ("Select", "Date of Birth", "Nick Name", "Favorite Book")
                self.combo_security.current(0)
                self.combo_security.place(x=45, y=110, width=270)

                # label2
                sa = lb1 = Label(self.root2, text="Answer:", font=("times new roman", 15, "bold"), fg="#002B53",
                                 bg="#F2F2F2")
                sa.place(x=45, y=150)

                # entry2
                self.answer = ttk.Entry(self.root2, show="*", textvariable=self.var_sa, font=("times new roman", 15, "bold"))
                self.answer.place(x=45, y=180, width=270)

                # label2
                new_pwd = lb1 = Label(self.root2, text="New Password:", font=("times new roman", 15, "bold"),
                                      fg="#002B53", bg="#F2F2F2")
                new_pwd.place(x=45, y=220)

                # entry2
                self.new_pwd = ttk.Entry(self.root2, show="*", textvariable=self.var_pwd, font=("times new roman", 15, "bold"))
                self.new_pwd.place(x=45, y=250, width=270)

                # Creating Button New Password
                loginbtn = ttk.Button(self.root2, command=self.reset_pass, text='Reset Password')
                loginbtn.place(x=45, y=300, width=270, height=35)


# =====================main program Face deteion system====================

class Face_Recognition_System:
    def __init__(self, root):
        self.root = root
        body = panel(self.root)
        self.root.title("Face Recognition Attendance Management System")

        area = section(body, "Attendance workspace", "Local demo   /   Use synthetic records only")
        actions = [
            ("Students", "Manage the roster and search by name or roll number.", self.student_pannels),
            ("Face recognition", "Review a recognition session before saving results.", self.face_rec),
            ("Attendance", "Review daily records and transfer selected CSV rows.", self.attendance_pannel),
            ("Help", "Check the attendance workflow and input formats.", self.helpSupport),
            ("Train data", "Build a local LBPH model from labelled samples.", self.train_pannels),
            ("Dataset", "Open the private sample folder on this computer.", self.open_img),
            ("About", "Read about this demo and its limitations.", self.developr),
            ("Logout", "Close this workspace and return to login.", self.Close),
        ]
        for index, action in enumerate(actions):
            action_tile(area, index, *action)

    def open_img(self):
        app_paths.open_dataset()

    # ==================Functions Buttons=====================
    def student_pannels(self):
        self.new_window = Toplevel(self.root)
        self.app = Student(self.new_window)

    def train_pannels(self):
        self.new_window = Toplevel(self.root)
        self.app = Train(self.new_window)

    def face_rec(self):
        self.new_window = Toplevel(self.root)
        self.app = Face_Recognition(self.new_window)

    def attendance_pannel(self):
        self.new_window = Toplevel(self.root)
        self.app = Attendance(self.new_window)

    def developr(self):
        messagebox.showinfo("About", "Local Tkinter and MySQL demonstration. "
                            "Recognition accuracy has not been established.", parent=self.root)

    def helpSupport(self):
        messagebox.showinfo("Help", "Save a synthetic student first. Enter dates as DD/MM/YYYY "
                            "and times as HH:MM:SS. Select an imported row and click Save row.",
                            parent=self.root)

    def Close(self):
        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    app = Login(root)
    root.mainloop()
