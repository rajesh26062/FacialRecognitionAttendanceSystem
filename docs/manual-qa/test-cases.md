# Manual QA runbook

Run on a dedicated synthetic demo. Use an unused `@example.invalid` address, made-up recovery answer and disposable password, never a personal credential. Record only case ID, actual behavior, result, issue ID and sanitized evidence reference. A missing observation stays pending. Use a new identifier on every retest. Camera and enrollment are disabled by default. Only explicit, session-specific consent opens the supervised exception below.

| Case | User action | Expected observation |
| --- | --- | --- |
| MQA-01 | Open the login window. Wait five seconds. | Both input boxes and all actions are readable. Clock hands and time advance. |
| MQA-02 | Click Login with blank fields. Dismiss the message. Type disposable text into Password and clear it. | A validation message appears. Typed password is masked. No dashboard opens. |
| MQA-03 | Open registration. Use Demo / Tester, phone 0000000000, a fresh example.invalid address and invented recovery details. Try a mismatched confirmation, then matching entries and the demo acknowledgement. | Mismatch fails, corrected registration succeeds. |
| MQA-04 | Submit the same email again after refilling cleared fields. | Duplicate address rejected. |
| MQA-05 | Return to login. Try a wrong password, then the registered one. | Only correct entry opens the dashboard. |
| MQA-06 | Log out. Enter the email and open password recovery. Try an incorrect answer, then the correct one and a fresh disposable password. | Wrong answer fails. Old password stops working. New one succeeds. |
| MQA-07 | Inspect dashboard, Help, About, Students and Attendance. Close child windows. | Relevant local screens open and keyboard focus returns. No capture required. |
| MQA-08 | Add a fictitious student with a new positive numeric ID, roll QA-51 and all visible fields completed. Choose Without Image. Change its name and Update. | The new row persists with the revised name. |
| MQA-09 | Search exact name, exact roll and finally an unmatched value containing an apostrophe. Use Show All. | Matches are correct, a miss clears old results and Show All restores records. |
| MQA-10 | Enter two daily rows for the synthetic student at 09:00:00 on 01/02/2026 and 02/02/2026. Update the second status only. | Day one remains unchanged. Day two reflects the new status. |
| MQA-11 | Repeat the second ID and date. Try an invalid date and an empty roll. Cancel a deletion prompt. | Duplicates and invalid input are rejected. Cancel preserves data. |
| MQA-12 | Import the supplied six-column synthetic CSV, cancel a second import and export to a new private filename. | The preview survives cancel. Export matches the original fields. |
| MQA-13 | With the demo server stopped, launch login and attempt sign-in. Restart the server for a valid sign-in. | A safe connection message appears during outage and normal access resumes after restart. |
| MQA-14 | Resize a panel below its content width and height. Use scrollbars. Check contrast and tab navigation. | Fields and buttons remain reachable. |
| MQA-15 | Logout, close and reopen the app. Sign in again. | New launch requires login. Existing synthetic edits persist. |
| MQA-16 | Blocked until separate camera approval. Preview with a consenting adult in a private space. Cancel without saving. | Camera releases. No image or attendance entry saved. |
| MQA-17 | Blocked pending consent, enrollment and retention decisions. Evaluate known and unseen subjects on independent samples. | Record aggregate false matches and misses. Never include images, labels or personal records. |
| MQA-18 | After fixes, repeat affected cases, verify evidence and review all remaining risks. | Traceable retests and explicit acceptance of residual risks. |

Use the QA operator for server changes. Do not use an existing roster, live data, personal images or personal contact information. Do not click capture controls during a camera-free session.

## Supervised single-participant supplement

The original camera-free baseline remains unchanged. This exception requires the participant to initiate both camera stages. Use a blank backdrop with no bystanders or personal material. Stop on any unexpected participant. Keep video processing local. Do not take screenshots or record images, microphone audio or model files.

- MQA-14. Resize Attendance, drag both outer scrollbars and the saved table horizontal thumb. Confirm the status column is readable.
- MQA-16. Request a video-only preview. Display a masked face crop locally. Cancel before enrollment, check the camera indicator, release the handle and verify that the camera can reopen. No attendance on cancel.
- MQA-17. Reserve an unused synthetic identifier and roll. Train in memory from one normalized face crop. Require three consecutive matching detections on later frames, then stop the camera. Save a fictional profile only on a match. Restrict the temporary daily export to that identifier. Repeat the export, import the single result and save it through Attendance. Repeat the insert to check rejection. Use an independent read-only transaction to check the exact ID, roll, fictional name, local date, time, Present status and one row. No other roster changes.
- MQA-18. Review actual results, release and cleanup evidence, defects and residual risks. The one-participant supplement cannot evaluate unseen people or establish recognition accuracy. Do not extend session consent to future runs.

## Standard camera button compatibility retest

Use fresh, explicit permission for each supervised session. Never rerun a live test on earlier consent. Start in a new private runtime with a synthetic student and isolated database. Keep other participants and identifiable surroundings out of view. No screenshots while a camera is active.

1. Students → select the fresh profile → Take image. Confirm a single sample. Verify success and camera release. Esc or closing the preview must discard an unfinished batch.
2. Train data → Train model. Use only this run’s sample. Confirm completion.
3. Face recognition → Take attendance. Confirm the camera opening, check the local match label, then wait for release. Verify exactly one present before agreeing to the temporary CSV. Cancel if the result differs.
4. Attendance → Import CSV. Select only the fresh profile’s Present row. Verify the time, date and identity before Save row. Repeat Save for the same key and expect a duplicate warning. Compare the single row to the export in an independent read-only SQL transaction.
5. Close the application, remove only session-created private files and verify shutdown. Distinguish physical camera results from simulations, including Windows routing checks.
