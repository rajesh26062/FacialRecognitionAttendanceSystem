from ui_helpers import section, panel
import app_paths
from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
import cv2
import numpy as np
from tkinter import messagebox


def train_model(faces, ids):
    """Train locally. The caller decides whether to persist the model."""
    model = cv2.face.LBPHFaceRecognizer_create()
    model.train(faces, np.array(ids, dtype=np.int32))
    return model


class Train:

    def __init__(self, root):
        self.root = root
        body = panel(self.root, 1280, 700)
        self.root.title("Data Loading")

        area = section(body, "Train a model", "Only use approved local samples.")
        ttk.Button(area, command=self.train_classifier, text="Train model").place(x=500, y=182, width=280, height=46)

    def train_classifier(self):
        data_dir = app_paths.dataset_dir()
        faces, ids = [], []
        for path in sorted(data_dir.glob("student.*.*.jpg")):
            parts = path.name.split(".")
            if len(parts) != 4 or not parts[1].isdigit() or path.is_symlink():
                continue
            with Image.open(path) as img:
                faces.append(np.array(img.convert("L").resize((200, 200)), dtype=np.uint8))
            ids.append(int(parts[1]))
        if not faces:
            return messagebox.showerror("Training", "Capture a labelled sample first.", parent=self.root)
        if app_paths.MODEL.is_symlink():
            return messagebox.showerror("Training", "Invalid model path.")
        model = train_model(faces, ids)
        model.write(str(app_paths.MODEL))
        messagebox.showinfo("Result", "Training complete.", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = Train(root)
    root.mainloop()
