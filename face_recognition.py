import csv
from ui_helpers import section, panel
import app_paths
import camera
from tkinter import *
from tkinter import ttk
from database import connect_db
import cv2
from tkinter import messagebox
from datetime import datetime
import time
import sys

def identify(model, crop, names):
    """Apply the same LBPH cutoff to a live crop or a test fixture."""
    label, distance = model.predict(cv2.resize(crop, (200, 200)))
    student = str(label)
    return student if student in names and int(100 * (1 - distance / 300)) > 77 else None


class Face_Recognition:

    def __init__(self, root):
        self.root = root
        body = panel(self.root, 1280, 680)
        self.root.title("Face Recognition Based Attendance Management System")

        area = section(body, "Recognition", "Camera use requires permission. Verify proposed attendance before saving.")
        ttk.Button(area, command=self.face_recog, text="Take attendance").place(x=500, y=182, width=280, height=46)

    def record_session(self, present, now=None, *, only_student=None):
        """Append at most one row per student per day across camera sessions."""
        app_paths.runtime_dir()
        now = now or datetime.now()
        day = now.strftime("%d/%m/%Y")
        path = app_paths.ATTENDANCE
        if path.is_symlink():
            raise ValueError("Refusing a linked attendance export")
        with connect_db() as db, db.cursor() as cur:
            query = "SELECT Student_ID, Roll_No, Name FROM student"
            if only_student is None:
                cur.execute(query)
            else:
                cur.execute(query + " WHERE Student_ID=%s", (only_student,))
            roster = cur.fetchall()
        with path.open("a+", newline="", encoding="utf-8") as file:
            file.seek(0)
            seen = {(row[0], row[4]) for row in csv.reader(file, skipinitialspace=True) if len(row) == 6}
            writer = csv.writer(file)
            for student, roll, name in roster:
                if (student, day) not in seen:
                    status = "Present" if student in present else "Absent"
                    writer.writerow((student, roll, name, now.strftime("%H:%M:%S"), day, status))

    def face_recog(self):
        if not app_paths.MODEL.is_file():
            return messagebox.showerror("Recognition", "Train a local model first.")
        if not messagebox.askyesno("Camera", "Start a ten-second session? Esc cancels attendance."):
            return
        detector = cv2.CascadeClassifier(str(app_paths.CASCADE))
        model = cv2.face.LBPHFaceRecognizer_create()
        try:
            model.read(str(app_paths.MODEL))
        except cv2.error:
            return messagebox.showerror("Recognition", "Cannot load the local model.", parent=self.root)
        with connect_db() as db, db.cursor() as cur:
            cur.execute("SELECT Student_ID, Name FROM student")
            names = dict(cur.fetchall())
        present = set()
        try:
            with camera.Preview(self.root, "Face Recognition") as preview, camera.capture() as device:
                start = time.monotonic()
                while time.monotonic() - start < 10:
                    gray = camera.read_gray(device)
                    faces = detector.detectMultiScale(gray, 1.1, 10)
                    if sys.platform == "darwin" and len(faces) > 1:
                        raise camera.CameraError("More than one face detected. Session cancelled.")
                    face, label = None, "Face forward"
                    for x, y, w, h in faces:
                        face = camera.face_crop(gray[y:y+h, x:x+w])
                        student = identify(model, face, names)
                        if student is not None:
                            present.add(student)
                        label = names.get(student, "Unknown")
                    key = preview.show(face, f"{label} • Enter finishes, Esc cancels")
                    if key == 27:
                        return
                    if key == 13:
                        break
        except camera.CameraError as exc:
            return messagebox.showerror("Camera", str(exc), parent=self.root)
        if not present:
            return messagebox.showinfo("Attendance", "No match. Attendance was not saved.", parent=self.root)
        if messagebox.askyesno("Attendance", f"Save {len(present)} present and remaining students absent?"):
            self.record_session(present)


if __name__ == "__main__":
    root = Tk()
    obj = Face_Recognition(root)
    root.mainloop()
