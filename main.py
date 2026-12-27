"""The alternate entry point also requires teacher login."""
from tkinter import Tk

from login import Face_Recognition_System, Login


if __name__ == "__main__":
    root = Tk()
    app = Login(root)
    root.mainloop()
