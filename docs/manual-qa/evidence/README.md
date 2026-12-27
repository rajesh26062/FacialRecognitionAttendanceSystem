# Evidence policy

The screenshots linked from the project overview demonstrate automated fixture states only. They are not human sign-off. Record live observations by case number without passwords, recovery answers, email addresses, student identifiers or biometric material. Save redacted evidence only after review. Runtime exports and logs stay outside the candidate.

## 2026-12-27 · Sanitized observation log

These are contemporaneous notes from window, alert and table inspections. No raw session capture, account values or CSV contents are included. The earlier screenshots predate the registration label and table changes.

| Cases | Evidence |
| --- | --- |
| MQA-01–07 | [Human observations](../execution-results.md#observation-log), including one supplemental duplicate-count check. |
| MQA-08–09 | Save and Update each showed “Student saved.” After relaunch, Shift+Tab then Up highlighted the revised row and populated the form including Without Image. Post-fix search counts were 1, 1, 0, 4 in runbook order. |
| MQA-10–11 | Three “Attendance saved.” alerts. “Could not save. Check for a duplicate student and date.” appeared on retry. “Complete all fields using HH:MM:SS and DD/MM/YYYY.” appeared twice. Delete sheet dismissed with No. After restart Up and Down changed both the selected date and status in the form. Duplicate retest returned focus to the form. |
| MQA-12 | Native Open selected only the approved fixture. Preview displayed two rows before and after the second Open was cancelled. Native Save used a new file in the private QA directory. Parsed row lists matched, including all six columns. |
| MQA-13, 15 | Offline alert contained only the settings and server guidance. Online Login opened the dashboard. Logout returned to login with the password box empty. Fresh process displayed login first. The isolated server identity was checked on both online launches. |
| MQA-14 | A 2560 × 1354 window capture was reduced to 1734 × 874 pixels. Tab shifted the viewport vertically, horizontally and back. Pointer movement of the scrollbar thumb was inconclusive. |
| MQA-18 | Registration displayed “Use synthetic demo data only” in full. Student name showed in full. Attendance keyboard focus returned after the duplicate alert. See regression results for automated checks. |

Runtime artifacts remain outside this export in the private QA directory. No new screenshots were saved.

**2026-12-27 · MQA-03 / QA-02 · Human retest PASS.** The tester reported the expected unchecked warning followed by successful registration with the same details after checking the box. Both messages are recorded verbatim in the [execution record](../execution-results.md).

## Targeted retest log

2026-12-27 · Synthetic data only. No raw screenshots retained.

- MQA-08–09, AI-assisted GUI. Without Image selected. “Student saved.” appeared for both Save and confirmed Update. Exact roll search reduced the result to one row. After relaunch, the selected row retained its revised name. The table showed the full name, while narrow single-line editors show only part of long text at once. Keyboard scrolling exposed Phone Number and the complete matching zero-filled value.
- MQA-10, AI-assisted GUI. The success sheet closed normally. Focus highlighting moved from Date to Status. The new row remained after relaunch. The original nine-digit roll fixture was clipped before the width change and fully readable afterwards.
- MQA-14, AI-assisted GUI. Native corner drag reduced a 2560 × 1354 capture to 1790 × 940 pixels. Tab brought the right-hand controls and selected report row into view. Right exposed the date and status. Mouse drags on inner and outer thumbs produced no verified movement. Diagnostic listeners logged no scrollbar press or release. This cannot distinguish desktop input delivery from a physical mouse issue.
- Automated database checks. Zero matching students before creation. Subsequent checks found one student matching the edited fixture and one matching daily entry. Final managed server exit confirmed both socket and PID file absent.
- Automated Tk component checks. Database fetch stubbed, real widgets. Verified arrow bindings and horizontal callback travel to both ends in the student table, CSV preview and saved attendance table. Phone heading and saved roll width assertions passed. No pointer input was simulated in these component checks.

## Supervised acceptance log · 2026-12-27

Sanitized operator observations and process events only. No frame, sample, model, identity, exact attendance timestamp or student key is included.

1. **MQA-14.** Participant confirmed successful resize and scrollbar use. Outer horizontal and vertical scroll ranges changed. The earlier desktop input limitation did not reproduce for the participant.
2. **MQA-16.** Initial video open failed. The camera handle was released and the server stopped. Video authorization was subsequently reported as granted. The native fallback selected the built-in camera only. A local masked preview appeared. Cancel stopped the capture session before training. Participant confirmed the light went off. That process then stopped at the ready screen, so no live match was credited to it.
3. **MQA-17.** A separate live-only window in the same supervised session verified fresh keys and reopened the camera on the participant’s click. A single normalized, masked crop was used for training in memory. After a pause the candidate classifier matched three successive detections. Capture stopped before persistence. The participant observed automatic window closure.
4. **Automated integration.** A synthetic profile was inserted with no stored photo. The daily export was restricted to that profile. A second same-day call with a different second left the original row unchanged. The real Attendance importer read the temporary CSV through a supplied file path. The selected row matched before Save. A second Save returned a duplicate warning. A separate application connection opened a read-only transaction and compared the entire returned row to the expected synthetic ID, fictional name, roll, local date and time to the second, and Present status. Exactly one matching row remained for that ID.
5. **Privacy and cleanup.** Video-only input. Transient full frames were processed locally to locate a face, with only the masked crop displayed. No raw frames, biometric crops or live model were written to disk. Process exit released in-memory state. Session CSV and its private temporary directory were removed. The synthetic profile and single attendance row remain in the isolated database. No earlier test records were removed. The live process and later mock regression both reported server shutdown.

## Standard GUI compatibility retest · 2026-12-27

Fresh permission applied only to this supervised run. The previous native wrapper results remain separate. A local launcher seeded a new fictional database profile and opened the real dashboard with a new owner-only runtime. Login and profile registration were outside this retest. The camera callbacks, training, CSV and attendance functions were not mocked. Desktop automation was paused during live video.

- Review of the earlier failed attempt showed an unsuccessful OpenCV AVFoundation open, followed by a later successful native session. No diagnostic established the original driver or permission cause. The former GUI actions both used an unchecked OpenCV default-device constructor.
- AI-assisted GUI selected the new student and invoked Take image. The participant confirmed one sample, reported the save message and observed the indicator turn off. The scoped runtime contained the expected sample.
- AI-assisted GUI selected Train data and Train model. The standard dialog reported “Training complete.” A local model file was present. No sample or model contents were inspected.

- AI-assisted GUI opened Face recognition → Take attendance. The participant authorized capture, reported the correct label and camera light off, and confirmed the one-present export. The temporary CSV contained one Present result and seven synthetic absences. Only the new Present record was selected for Save row.
- GUI messages were “Attendance saved.” and then “Could not save. Check for a duplicate student and date.” The independent query returned one target record after both submissions. All six fields matched the selected row. Local date and time fell within the observed test interval.
- Exit status zero. Before cleanup, one sample and a trained model were present. The session-specific directory, including sample, model and export, was removed. The synthetic student and one attendance row were preserved. The private MySQL process stopped and socket and PID markers were absent. No camera frames or biometric screenshots are part of the evidence.
