"""Offline checks with generated patterns. No physical camera or live DB."""
import csv
from datetime import datetime
import io
import unittest
from unittest.mock import MagicMock, patch

import cv2
import numpy as np

import camera
import accounts
import app_paths
from attendance import Attendance
from face_recognition import Face_Recognition
import prepare_protobuf
from student import Student, single_sample
from train import train_model
from face_recognition import identify


class MemoryFile(io.StringIO):
    def __exit__(self, *args):
        return False


class OfflineFlows(unittest.TestCase):
    def test_salted_secret(self):
        value = "synthetic test input"
        record = accounts.encode_secret(value)
        self.assertNotEqual(record, accounts.encode_secret(value))
        self.assertTrue(accounts.matches(value, record))
        self.assertFalse(accounts.matches(value.upper(), record))

    def test_non_login_records(self):
        for record in (None, "", "unencoded", "broken$1$2$3"):
            self.assertFalse(accounts.matches("unencoded", record))

    def test_invalid_bottle(self):
        with self.assertRaises(ValueError):
            prepare_protobuf.verified_libraries(b"not an archive")

    def test_single_sample_and_scoped_prediction(self):
        pattern = np.random.default_rng(12).integers(0, 256, (200, 200), dtype=np.uint8)
        detector = MagicMock()
        box = (0, 0, 200, 200)
        for boxes in ([], [box, box]):
            detector.detectMultiScale.return_value = boxes
            self.assertIsNone(single_sample(pattern, detector))
        detector.detectMultiScale.return_value = [box]
        crop = single_sample(pattern, detector)
        model = train_model([crop], [7])
        self.assertEqual(identify(model, crop, {"7"}), "7")
        self.assertIsNone(identify(model, crop, {"8"}))
        reject = MagicMock()
        reject.predict.return_value = (7, 100)
        self.assertIsNone(identify(reject, crop, {"7"}))

    @patch("face_recognition.connect_db")
    @patch("face_recognition.app_paths.runtime_dir")
    @patch("face_recognition.app_paths.ATTENDANCE")
    def test_single_student_daily_export(self, path, runtime, connect):
        path.is_symlink.return_value = False
        stream = MemoryFile()
        path.open.return_value = stream
        cur = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        cur.fetchall.return_value = [("7", "A", "Demo")]
        obj = Face_Recognition.__new__(Face_Recognition)
        for _ in range(2):
            obj.record_session({"7"}, datetime(2026, 1, 2, 9), only_student="7")
        cur.execute.assert_called_with("SELECT Student_ID, Roll_No, Name FROM student WHERE Student_ID=%s", ("7",))
        self.assertEqual(list(csv.reader(io.StringIO(stream.getvalue()))),
                         [["7", "A", "Demo", "09:00:00", "02/01/2026", "Present"]])

    def test_real_lbph_on_patterns(self):
        samples = np.random.default_rng(123).integers(0, 256, (2, 200, 200), dtype=np.uint8)
        model = cv2.face.LBPHFaceRecognizer_create()
        model.train(list(samples), np.array([1, 2], dtype=np.int32))
        self.assertEqual(model.predict(samples[1])[0], 2)
        detector = cv2.CascadeClassifier(str(app_paths.CASCADE))
        self.assertFalse(detector.empty())
        self.assertEqual(len(detector.detectMultiScale(np.zeros((200, 200), np.uint8))), 0)

    @patch("face_recognition.connect_db")
    @patch("face_recognition.app_paths.runtime_dir")
    @patch("face_recognition.app_paths.ATTENDANCE")
    def test_daily_csv(self, path, runtime, connect):
        path.is_symlink.return_value = False
        stream = MemoryFile()
        path.open.return_value = stream
        cur = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        cur.fetchall.return_value = [("10", "A", "QA, Sample"), ("1", "B", "Test")]
        obj = Face_Recognition.__new__(Face_Recognition)
        for day in (1, 1, 2):
            obj.record_session({"10"}, datetime(2026, 1, day, 9, 2, 3))
        rows = list(csv.reader(io.StringIO(stream.getvalue())))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0], ["10", "A", "QA, Sample", "09:02:03", "01/01/2026", "Present"])
        self.assertEqual(rows[1][-1], "Absent")

    @patch("attendance.filedialog.askopenfilename", return_value="")
    @patch("attendance.app_paths.runtime_dir")
    def test_cancel_import(self, runtime, choose):
        ui = Attendance.__new__(Attendance)
        ui.root = None
        ui.rows = [["existing"]]
        ui.importCsv()
        self.assertEqual(ui.rows, [["existing"]])

    @patch("attendance.messagebox.showerror")
    @patch("attendance.filedialog.askopenfilename", return_value="test.csv")
    @patch("attendance.app_paths.runtime_dir")
    def test_bad_csv(self, runtime, choose, error):
        ui = Attendance.__new__(Attendance)
        ui.root = None
        with patch("builtins.open", return_value=MemoryFile("1,2,3")):
            ui.importCsv()
        error.assert_called_once()

    @patch("student.messagebox.showerror")
    @patch("camera.open_device")
    def test_invalid_camera_id(self, camera, error):
        ui = Student.__new__(Student)
        ui.var_std_id = MagicMock()
        for value in ("0", "-1", "01", "abc", "2147483648"):
            ui.var_std_id.get.return_value = value
            ui.generate_dataset()
        self.assertEqual(error.call_count, 5)
        camera.assert_not_called()

    @patch("attendance.messagebox.askyesno", return_value=True)
    @patch("attendance.connect_db")
    def test_delete_scoped_to_date_mock_only(self, connect, confirm):
        ui = MagicMock()
        ui.var_id.get.return_value = "1"
        ui.var_date.get.return_value = "01/01/2026"
        Attendance.delete_data(ui)
        cur = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        cur.execute.assert_called_once_with("DELETE FROM stdattendance WHERE std_id=%s AND std_date=%s",
                                            ("1", "01/01/2026"))

    @patch("student.messagebox.askyesno", return_value=False)
    @patch("student.connect_db")
    def test_cancel_student_delete(self, connect, confirm):
        ui = MagicMock()
        ui.var_std_id.get.return_value = "1"
        Student.delete_data(ui)
        connect.assert_not_called()

    @patch("face_recognition.messagebox.showerror")
    @patch("face_recognition.app_paths.MODEL")
    @patch("camera.open_device")
    def test_no_model_no_camera(self, camera, model, error):
        model.is_file.return_value = False
        Face_Recognition.face_recog(MagicMock())
        error.assert_called_once()
        camera.assert_not_called()

class CameraTests(unittest.TestCase):
    @patch("camera.cv2.VideoCapture")
    @patch("camera._mac_device")
    def test_backend_choice(self, native, opencv):
        with patch.object(camera.sys, "platform", "darwin"):
            with camera.capture() as device:
                self.assertIs(device, native.return_value)
            native.return_value.release.assert_called_once()
            native.side_effect = OSError
            with self.assertRaises(camera.CameraError):
                camera.open_device()
            opencv.assert_not_called()
        with patch.object(camera.sys, "platform", "win32"):
            with camera.capture() as device:
                self.assertIs(device, opencv.return_value)
            opencv.assert_called_once_with(0)
            opencv.return_value.release.assert_called_once()

    @patch("camera.open_device")
    def test_unavailable_and_read_failure(self, opened):
        device = opened.return_value
        device.isOpened.return_value = False
        with self.assertRaises(camera.CameraError), camera.capture():
            self.fail("A closed camera was accepted")
        device.release.assert_called_once()
        device.isOpened.return_value = True
        device.read.return_value = (False, None)
        with self.assertRaises(camera.CameraError), camera.capture() as active:
            camera.read_gray(active)
        self.assertEqual(device.release.call_count, 2)

    @patch("camera.open_device")
    @patch("student.simpledialog.askinteger", return_value=None)
    @patch("student.connect_db")
    def test_decline_enrollment(self, connect, consent, opened):
        Student.generate_dataset(self.student())
        opened.assert_not_called()

    def student(self):
        ui = MagicMock()
        ui.var_std_id.get.return_value = "123"
        return ui

    @patch("student.connect_db")
    @patch("student.simpledialog.askinteger", return_value=2)
    @patch("student.app_paths.dataset_dir")
    @patch("student.single_sample")
    @patch("camera.Preview")
    @patch("camera.open_device")
    def test_cancel_enrollment_discards_batch(self, opened, preview, sample, folder, consent, connect):
        path = folder.return_value.__truediv__.return_value
        path.exists.return_value = path.is_symlink.return_value = False
        frame = np.zeros((200, 200), np.uint8)
        opened.return_value.read.return_value = (True, frame)
        sample.return_value = frame
        preview.return_value.__enter__.return_value.show.side_effect = [None, 27]
        Student.generate_dataset(self.student())
        path.open.assert_not_called()
        opened.return_value.release.assert_called_once()

    @patch("face_recognition.messagebox")
    @patch("face_recognition.connect_db")
    @patch("face_recognition.app_paths.MODEL")
    @patch("face_recognition.cv2.face.LBPHFaceRecognizer_create")
    @patch("camera.Preview")
    @patch("camera.open_device")
    def test_recognition_cancel_and_no_match(self, opened, preview, model, path, connect, dialogs):
        ui = MagicMock()
        opened.return_value.read.return_value = (True, np.zeros((200, 200), np.uint8))
        preview.return_value.__enter__.return_value.show.side_effect = [27, 13]
        for _ in range(2):
            Face_Recognition.face_recog(ui)
        self.assertEqual(opened.return_value.release.call_count, 2)
        self.assertEqual(dialogs.askyesno.call_count, 2)
        ui.record_session.assert_not_called()
