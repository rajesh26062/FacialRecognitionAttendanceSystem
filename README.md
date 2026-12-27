# Facial Recognition Attendance System

A local Python desktop learning project for registering teachers, managing a synthetic student roster and reviewing daily attendance. Use fictional inputs only. Do not rely on this project for real attendance decisions.

![Attendance with two synthetic examples](docs/screenshots/attendance.png)

[Login](docs/screenshots/login.png) · [Registration](docs/screenshots/register.png) · [Workspace](docs/screenshots/dashboard.png) · [Student search](docs/screenshots/student.png)

These synthetic screenshots show the earlier QA build. The current build uses a synthetic-only registration acknowledgement and revised table headings and widths.

## Features

- Register a fictional teacher, sign in and reset a demo password using a recovery question.
- Add and edit students. Search by exact name or roll number.
- Capture consented face samples, train a local LBPH model and review recognition results.
- Preview and export six-column CSV files. Save selected rows to MySQL and update attendance by student and date.
- Prevent duplicate daily entries for the same student. Cancel camera sessions without saving attendance.

## Tech Stack

The dependency file specifies ranges. The last column shows the versions used for the Mac demo.

| Component | Requirement | Tested version |
| --- | --- | --- |
| Python | 3.11 with Tk support | 3.11.18 |
| Tkinter | Included with a Tk-enabled Python build | Tcl/Tk 8.6.19 |
| OpenCV Contrib | `opencv-contrib-python>=4.10,<5` | 4.14.0.94 |
| LBPH (Local Binary Patterns Histograms) | Included in OpenCV Contrib | Same OpenCV build |
| NumPy | `numpy>=1.26,<3` | 2.4.6 |
| Pillow | `Pillow>=10,<14` | 13.0.0 |
| MySQL Server | Separate installation, 8.4 for the demo helper | 8.4.13 |
| MySQL Connector/Python | `mysql-connector-python>=8.4,<10` | 9.7.0 |
| python-dotenv | `python-dotenv>=1.0,<2` | 1.2.4 |

## Project Structure

| Path | Purpose |
| --- | --- |
| `login.py`, `register.py`, `accounts.py` | Dashboard, sign-in, registration and recovery |
| `student.py`, `attendance.py` | Student records, daily attendance and CSV review |
| `camera.py`, `mac_camera.py` | Camera lifecycle, preview and Mac video support |
| `train.py`, `face_recognition.py` | LBPH training, recognition and attendance proposals |
| `database.py`, `local_mysql.py`, `setup_demo.py`, `demo_setup.sql` | Database configuration, local server and synthetic fixtures |
| `tests/`, `tools/`, `docs/` | Regression tests, release checks and QA evidence |

## Set up a clean working copy

The automated server helper targets Apple Silicon with an existing Homebrew MySQL 8.4 installation. Use a short checkout path for the Unix socket, Python 3.11 with Tk and an unused local TCP port 3307. Do not reuse credentials or import production records.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B local_mysql.py init
.venv/bin/python -B local_mysql.py check
```

Skip environment creation and initialization on a prepared machine. The helper generates owner-only credentials and synthetic records. The bootstrap server uses a local socket with networking disabled. The application receives only read and write access to the demo schema after setup. It uses `127.0.0.1:3307`. No automatic service is installed.

A specific macOS 27 arm64 MySQL build expects Protobuf 37.0 when the system may have 37.1. Only for that exact mismatch, review `prepare_protobuf.py` before running it once. It fetches the pinned public Homebrew archive, checks its digest and extracts three local libraries. It requires installed Abseil. The override applies to the server process only. Other platforms require a separately provisioned MySQL 8.4 server.

## Run

1. Start `.venv/bin/python -B local_mysql.py start`. Wait for the ready message.
2. From another terminal in the same checkout run `.venv/bin/python -B login.py`.
3. Register a fictitious teacher with an unused `@example.invalid` address and disposable recovery details. The seeded teacher cannot sign in. Use the login button to return to the sign-in screen.
4. Try an exact name or roll number search in Students. In Attendance, the left table previews an imported CSV and the right table shows saved records. Select an imported row before clicking Save row. Update targets one ID and date.
5. Close the app and stop the foreground server with Ctrl+C.

Settings normally live in `.attendance-local/.env`. An absolute, owner-only `ATTENDANCE_STATE_DIR` can isolate a separate QA run. Use the same directory in both processes. Leave database environment overrides unset. The example configuration has no usable password.

After an operator confirms a session, its CSV contains one available result per student per day. Review proposed absences before saving. CSV order is student ID, roll, name, time, date and status. Use HH:MM:SS and DD/MM/YYYY. CSV and database updates are separate actions.

## Optional camera controls

The Mac camera buttons require an already authorized built-in wide-angle camera as the default. They use native AVFoundation for video only and do not select an external fallback. Other platforms keep OpenCV device zero. Check authorization or competing camera use if startup fails. No driver or privacy settings are changed by the app.

Use only an isolated demo and explicit participant permission. Take image defaults to one face sample. Esc or closing the preview discards an unfinished batch. Train model reads the runtime sample directory and writes a local model. Mac samples are masked, so use a new isolated dataset and retrain instead of mixing older samples. Samples and models persist in an ordinary run. Plan their cleanup before testing. Take attendance produces no export on cancellation or zero matches. A confirmed export can contain absences for other demo students. Import and save only the intended row.

## Verification

```sh
.venv/bin/python -B -m unittest discover -s tests -v
.venv/bin/python -B -m tests.desktop_demo
```

The second command needs the initialized demo server stopped and an interactive desktop. It adds synthetic rows and mocks camera input. Run `python -B tools/release_check.py` after staging the reviewed paths. In a Git checkout it checks the complete index and compares each allowed blob with the working copy. It skips ignored local data. In an isolated source export it checks the exact disk inventory. Neither mode clears historical data for publication.

[Validation scope](docs/validation.md) · [Manual test cases](docs/manual-qa/test-cases.md) · [Execution status](docs/manual-qa/execution-results.md)

## Limits

Open self-registration and recovery questions suit a demo only. Do not use real biometrics or personal records. A supervised single-participant check passed on the standard Mac GUI after an earlier wrapper test. One participant cannot establish general accuracy or false-match rates. Physical Windows camera testing remains unverified. No legacy media, trained model, runtime credentials or database is distributed with the source.

## License

[MIT License](LICENSE). Third-party dependencies retain their own licenses.

## Author / Contact

Rajesh Kishor Chaudhary · [@rajesh26062](https://github.com/rajesh26062) · Project email: rajeshtalks26@gmail.com
