# Manual execution record

**8 human passes · 7 AI-assisted GUI passes · 1 supervised preview pass · 1 scoped functional pass with accuracy pending · 1 review awaiting acceptance.** The [runbook](test-cases.md) defines the expected outcomes. MQA-01 through MQA-07 are human-executed manual QA, with an additional database check for MQA-04. The observations below preserve the original test build. Later fixes are tracked separately.

| Case | Scope | Current result |
| --- | --- | --- |
| MQA-01 | Launch, clock and layout | PASS |
| MQA-02 | Empty login, masking | PASS |
| MQA-03 | Teacher registration | PASS |
| MQA-04 | Duplicate rejection | PASS |
| MQA-05 | Login | PASS |
| MQA-06 | Recovery | PASS |
| MQA-07 | Dashboard | PASS |
| MQA-08 | Student creation and edit | PASS, AI-assisted GUI QA |
| MQA-09 | Search | PASS, AI-assisted GUI QA |
| MQA-10 | Attendance on two dates | PASS, AI-assisted GUI QA |
| MQA-11 | Duplicate and invalid attendance | PASS, AI-assisted GUI QA |
| MQA-12 | CSV round trip | PASS, AI-assisted GUI QA |
| MQA-13 | Database interruption and recovery | PASS, AI-assisted GUI QA |
| MQA-14 | Resizing and navigation | PASS, human retest plus earlier GUI checks |
| MQA-15 | Session restart | PASS, AI-assisted GUI QA |
| MQA-16 | Live camera preview | PASS, supervised human observation and device checks |
| MQA-17 | Live recognition | Functional PASS, supervised wrapper and standard GUI. Broader accuracy pending |
| MQA-18 | Final review | Functional QA and limitations accepted. Public exposure on hold |

## Observation log

For each run record the date, case, sanitized actual result, status, evidence and any defect or retest reference. Use [the runbook](test-cases.md).

### 2026-12-27 — User-reported observations

- **MQA-01 — PASS.** The login screen opened correctly. Fields and buttons were clearly visible. Clock seconds updated correctly and the displayed time was synchronized.
- **MQA-02 — PASS.** Clicking Login with both fields empty displayed “All fields are required.” The application stayed open and did not sign in. Dummy password characters appeared as masked dots.

Evidence comes from the tester’s direct observations. No defects reported for these two cases. No retest requested.

### 2026-12-27 — User-reported teacher registration

- **MQA-03 — PASS.** The teacher registration form was accessible. With different Password and Confirm Password values, the application displayed “Please enter and confirm the password correctly.” Registration succeeded with matching dummy passwords and the required checkbox selected. The tester reported no additional issue during this check.

### 2026-12-27 — MQA-03 / QA-02 human-executed acknowledgement retest — PASS

With complete synthetic details, the unchecked box should prevent registration. The tester saw “Confirm that you are using synthetic demo data only.” With the same details and the box checked, registration should succeed. The tester saw “Registration successful.” Both outcomes matched expectations. This retest preserves the original MQA-03 pass and does not add another case.

### 2026-12-27 — Duplicate registration

- **MQA-04 — PASS.** The tester reported “Email already registered.” when submitting the same synthetic email again. A separate read-only check verified the isolated MySQL server, schema and application account, then counted exactly one matching row in `regteach`. No credential or row contents were retrieved by the count query.

### 2026-12-27 — Login and initial dashboard view

- **MQA-05 — PASS.** The tester reported “Invalid email or password.” for an incorrect dummy password. The correct password opened the dashboard. The layout and visible controls appeared correct. No crash or database error was reported. The tester left the dashboard open. Dashboard navigation is recorded under MQA-07.

### 2026-12-27 — Password recovery

- **MQA-06 — PASS.** The tester confirmed the Forgot Password window opened correctly. An incorrect security answer produced “Check the question and answer.” The correct synthetic answer and a new dummy password produced “Password reset. Sign in with your new password.” The old password was rejected after reset. The new password authenticated successfully twice and opened the dashboard. The tester left the dashboard open.

### 2026-12-27 — Dashboard navigation

- **MQA-07 — PASS.** Help and About opened with readable text. About included the recognition accuracy disclaimer. The dashboard remained responsive after both popups closed. Students and Attendance opened with visible fields, buttons and correctly displayed layouts. The tester reported no unexpected error, overlap, freeze or crash. No records were modified and no camera-related controls were used.

### 2026-12-27 — AI-assisted GUI QA and supporting checks

Live macOS Tk windows were operated using keyboard navigation and native dialogs. The [sanitized observation log](evidence/README.md) records the actual interactions. Programmatic setup supplied a disposable account and prefilled masked credentials for the outage and restart sessions. Sign-in still required the real Login action. The teacher used for human QA was left unchanged.

| Case | Expected | Observed | Method and status |
| --- | --- | --- | --- |
| MQA-08 | Save without a photo, update name and retain changes. | Both saves succeeded. The edited row reappeared after restart. Two independent connection checks each found exactly one matching edited student. | GUI PASS plus database check |
| MQA-09 | Exact name and roll find one row, quoted miss clears results, Show All restores them. | Each exact query showed the same single row. The apostrophe miss showed zero rows and Show All restored four. | GUI PASS |
| MQA-10 | Two dates at the requested time, only the second status changes. | Both saves and the confirmed update succeeded. After restart, selecting each row showed Present then Absent. SQL confirmed both times and statuses. | GUI PASS plus database check |
| MQA-11 | Reject duplicate, impossible date and missing roll. Cancel preserves the row. | Duplicate warning and two validation errors appeared. No was selected on Delete. Exactly the two expected daily rows remained after restart. | GUI PASS plus database check |
| MQA-12 | Import, cancel another import, export identical fields. | Both preview rows survived Cancel. Export to a new private file succeeded. A CSV parser compared every field successfully. | GUI PASS plus automated 2 × 6 comparison |
| MQA-13 | Safe offline failure and successful recovery. | With server stopped, Login showed “Check the database settings and server.” No dashboard opened. A fresh online launch accepted the disposable login. | GUI PASS, real outage |
| MQA-14 | Reach controls on a smaller panel using scrollbars and keyboard. | Both scrollbars appeared. Following the fix, Tab brought lower toolbar, right actions and first field into view. Selected fields were distinguishable. Pointer drags did not visibly move the content. Both scrollbar callbacks passed programmatic checks. | GUI PARTIAL, human pointer and contrast check pending |
| MQA-15 | Logout returns to login, fresh process requires sign-in and retains edits. | Password field cleared. Fresh application and database processes opened at login. After sign-in the revised student and both attendance statuses persisted. | GUI PASS |
| MQA-16 | Preview and cancel safely under permission. | No camera session or preview attempted. | BLOCKED |
| MQA-17 | Assess independent live samples under consent. | No enrollment, biometric collection or accuracy evaluation. | BLOCKED |
| MQA-18 | Repeat affected cases and accept residual risks. | Targeted GUI and automated retests recorded in the [defect log](defect-log.md). Human review, consent decisions and final acceptance outstanding. | PARTIAL |

See the [regression summary](regression-summary.md) for the remaining human checks. No AI or automated result counts as a human pass.

### 2026-12-27 — Targeted non-camera retests

These supplemental observations do not increase the case totals. The operator launched the candidate dashboard directly with the existing isolated database and camera actions disabled. Login was outside the retest. The acknowledgement retest remains human-executed.

| Case | Expected | Actual and classification |
| --- | --- | --- |
| MQA-08–09 | Save a fresh student without an image, update and find a single readable row. Phone heading and value should agree with the editor. | AI-assisted GUI PASS. Both success sheets appeared. Roll search found one edited row. Left and Right revealed the full revised name and Phone Number with all ten digits intact. |
| MQA-10 / QA-06 | Successful save returns keyboard control to the open form. | AI-assisted GUI PASS. Save showed “Attendance saved.” After dismissal, five reverse tabs selected Date and Tab moved to Status without reopening. The saved row had the full edited name. |
| MQA-14 | Reduced window remains navigable and readable by keyboard and mouse. | AI-assisted GUI PARTIAL. Resize, Tab navigation, visible selection and horizontal arrow navigation passed. No visible displacement from scrollbar drags. Mouse operation remains unverified. |
| MQA-18 | Recheck affected controls and review risks. | Regression evidence updated. Final acceptance pending. |

See the [targeted evidence](evidence/README.md#targeted-retest-log) for supporting automated checks and limitations.

### 2026-12-27 — Supervised session and final QA review

The following results supersede earlier partial and blocked statuses for this session only. Historical observations above remain intact.

| Case | Expected | Observed and classification |
| --- | --- | --- |
| MQA-14 | Drag the outer axes and saved report scrollbar, then read status. | **Human PASS.** Participant confirmed all three moved, status was readable and the window was closed. Outer-axis changes were independently logged. The inner drag is supported by the human report. |
| MQA-16 | Preview, cancel without saving, release camera. | **Supervised PASS.** First OpenCV open failed. The built-in camera opened via native AVFoundation. Participant saw the preview and indicator turn off on Cancel. The session stopped before enrollment. Reopening succeeded in the live stage. |
| MQA-17 | Recognize the enrolled fictional profile on fresh frames. Save exactly one correct daily row. | **Controlled functional PASS.** Participant started the live-only stage and reported automatic closure. One in-memory sample trained LBPH. Three consecutive later detections matched. Candidate export, import and save functions were driven programmatically. Both duplicate checks and the independent SQL comparison passed. No unseen-person, repeatability or population accuracy assessment. |
| MQA-18 | Review regression evidence, issues, privacy and risks. | **Technical review complete.** See [readiness decision](regression-summary.md#release-readiness). At that checkpoint, owner acceptance, privacy clearance and release approvals remained open. |

The first live check was a supervised component integration with real video and MySQL. It did not exercise the stock camera buttons end to end. No AI desktop screenshots or remote inspection occurred during capture.

### 2026-12-27 — Standard GUI compatibility follow-up

The fresh permission for this follow-up ended with the session. The [earlier supervised evidence](evidence/README.md) remains valid for its original scope. No additional case is counted for a retest.

| Case | Expected | Actual and method |
| --- | --- | --- |
| MQA-16 follow-up | Standard Take image opens the built-in camera and releases it after one sample. | PASS. AI-assisted GUI selected the new profile and opened Take image. The participant confirmed capture, reported one saved sample and observed the camera indicator turn off. A local count verified one sample. Cancellation on the revised code was tested with simulated input. The earlier physical cancel was in the supervised wrapper. |
| MQA-17 enrollment and training | Use only the fresh sample and create a local model. | PASS. AI-assisted GUI invoked Train data → Train model. The standard success dialog appeared and a model file existed in the fresh runtime. |
| MQA-17 recognition | Reopen the same camera through Take attendance, identify the consenting participant and release video. | PASS. AI-assisted GUI opened the prompt. Participant confirmed a ten-second session, correct fictional label, camera indicator off and approval of one present result. Exactly one Present row was confirmed in the temporary CSV. |
| MQA-17 persistence | Import and save only the matching row. Reject a duplicate and retain one correct record. | PASS. AI-assisted GUI used Import CSV and Save row. The first submission succeeded and the second produced a duplicate warning. An independent read-only transaction verified one row equal to the export across all six fields, including the correct synthetic key, local date and time inside the test interval, and Present status. |
| MQA-18 follow-up | Review fixes, regression, cleanup and remaining risks. | Technical review complete. Mac compatibility blocker closed for the tested setup. At that checkpoint, owner acceptance, privacy sign-off and release gates remained open. |

The launcher opened the production dashboard class directly after seeding a fictional student. Normal camera, model, import and save buttons were used. Login and registration were outside this targeted run. No camera images were accessed through desktop automation.

### Owner review following the compatibility retest

The owner accepted the verified results and documented limitations. MQA-18 functional review is closed. Historical privacy clearance, Git approvals and hosted CI verification remain distinct gates. No further camera permission was given or used for integration.
