from ui_helpers import panel
from mysql.connector import Error as DatabaseError
from accounts import encode_secret
import app_paths
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from database import connect_db


class Register:
    def __init__(self, root):
        self.root = root
        self.root.title("Register an Account")
        body = panel(self.root, 1100, 600)
        self.root.configure(bg="#002B53")

        # ============ Variables =================
        self.var_fname = StringVar()
        self.var_lname = StringVar()
        self.var_cnum = StringVar()
        self.var_email = StringVar()
        self.var_ssq = StringVar()
        self.var_sa = StringVar()
        self.var_pwd = StringVar()
        self.var_cpwd = StringVar()
        self.var_check = IntVar()

        frame = Frame(body, highlightbackground="lightgray", highlightthickness=2, bg="#F2F2F2")
        frame.place(x=215, y=60, width=670, height=480)

        get_str = Label(frame, text="Register a Teacher Account", font=("times new roman", 20, "bold"), fg="#F2F2F2",
                        bg="#002B53")
        get_str.place(x=0, y=0, width=665, height=50)

        # label1
        fname = lb1 = Label(frame, text="First Name:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        fname.place(x=50, y=90)

        # entry1
        self.txtuser = ttk.Entry(frame, textvariable=self.var_fname, font=("times new roman", 15, "bold"))
        self.txtuser.place(x=50, y=120, width=270)

        # label2
        lname = lb1 = Label(frame, text="Last Name:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        lname.place(x=50, y=160)

        # entry2
        self.txtpwd = ttk.Entry(frame, textvariable=self.var_lname, font=("times new roman", 15, "bold"))
        self.txtpwd.place(x=50, y=190, width=270)

        # ==================== section 2 -------- 2nd Columan===================

        # label1
        cnum = lb1 = Label(frame, text="Contact:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        cnum.place(x=350, y=90)

        # entry1
        self.txtuser = ttk.Entry(frame, textvariable=self.var_cnum, font=("times new roman", 15, "bold"))
        self.txtuser.place(x=350, y=120, width=270)

        # label2
        email = lb1 = Label(frame, text="Email:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        email.place(x=350, y=160)

        # entry2
        self.txtpwd = ttk.Entry(frame, textvariable=self.var_email, font=("times new roman", 15, "bold"))
        self.txtpwd.place(x=350, y=190, width=270)

        # ========================= Section 3 --- 1 Columan=================

        # label1
        ssq = lb1 = Label(frame, text="Security Question:", font=("times new roman", 15, "bold"), fg="#002B53",
                          bg="#F2F2F2")
        ssq.place(x=50, y=230)

        # Combo Box1
        self.combo_security = ttk.Combobox(frame, textvariable=self.var_ssq, font=("times new roman", 15, "bold"),
                                           state="readonly")
        self.combo_security["values"] = ("Select", "Date of Birth", "Nick Name", "Favorite Book")
        self.combo_security.current(0)
        self.combo_security.place(x=50, y=260, width=270)

        # label2
        sa = lb1 = Label(frame, text="Security Answer:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        sa.place(x=50, y=300)

        # entry2
        self.txtpwd = ttk.Entry(frame, show="*", textvariable=self.var_sa, font=("times new roman", 15, "bold"))
        self.txtpwd.place(x=50, y=330, width=270)

        # ========================= Section 4-----Column 2=============================

        # label1
        pwd = lb1 = Label(frame, text="Password:", font=("times new roman", 15, "bold"), fg="#002B53", bg="#F2F2F2")
        pwd.place(x=350, y=230)

        # entry1
        self.txtuser = ttk.Entry(frame, show="*", textvariable=self.var_pwd, font=("times new roman", 15, "bold"))
        self.txtuser.place(x=350, y=260, width=270)

        # label2
        cpwd = lb1 = Label(frame, text="Confirm Password:", font=("times new roman", 15, "bold"), fg="#002B53",
                           bg="#F2F2F2")
        cpwd.place(x=350, y=300)

        # entry2
        self.txtpwd = ttk.Entry(frame, show="*", textvariable=self.var_cpwd, font=("times new roman", 15, "bold"))
        self.txtpwd.place(x=350, y=330, width=270)

        # Checkbutton
        checkbtn = Checkbutton(frame, variable=self.var_check, text="Use synthetic demo data only",
                               font=("times new roman", 13, "bold"), fg="#002B53", bg="#F2F2F2")
        checkbtn.place(x=40, y=370, width=270)

        # Creating Button Register
        loginbtn = ttk.Button(frame, command=self.reg, text='Register')
        loginbtn.place(x=50, y=410, width=270, height=35)

        # Creating Button Login
        loginbtn = ttk.Button(frame, command=self.root.destroy, text='Login')
        loginbtn.place(x=350, y=410, width=270, height=35)

    def reg(self):
        required = (self.var_fname, self.var_lname, self.var_cnum, self.var_email,
                    self.var_sa, self.var_pwd, self.var_cpwd)
        if self.var_ssq.get() in ("", "Select") or not all(field.get().strip() for field in required):
            messagebox.showerror("Error", "All fields are required!")
        elif (self.var_pwd.get() != self.var_cpwd.get()):
            messagebox.showerror("Error", "Please enter and confirm the password correctly!")
        elif (self.var_check.get() == 0):
            messagebox.showerror("Error", "Confirm that you are using synthetic demo data only.")
        else:
            try:
                with connect_db() as conn, conn.cursor() as cur:
                    email = self.var_email.get().strip()
                    if not email or "@" not in email:
                        return messagebox.showerror("Error", "Enter a valid email.")
                    cur.execute("SELECT 1 FROM regteach WHERE email=%s", (email,))
                    if cur.fetchone():
                        return messagebox.showerror("Error", "Email already registered.")
                    cur.execute("INSERT INTO regteach VALUES (%s,%s,%s,%s,%s,%s,%s)", (
                        self.var_fname.get(), self.var_lname.get(), self.var_cnum.get(), email,
                        self.var_ssq.get(), encode_secret(self.var_sa.get()), encode_secret(self.var_pwd.get())))
                    conn.commit()
                for field in (self.var_pwd, self.var_cpwd, self.var_sa):
                    field.set("")
                messagebox.showinfo("Success", "Registration successful!", parent=self.root)
            except (ValueError, DatabaseError):
                messagebox.showerror("Error", "Registration failed. Check the database.", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    app = Register(root)
    root.mainloop()