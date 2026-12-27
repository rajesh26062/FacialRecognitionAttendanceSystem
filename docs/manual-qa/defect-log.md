# Defects and retests

No human-reported candidate defects yet. This is not an acceptance result.

| Reference | Scope | Observation | Disposition |
| --- | --- | --- | --- |
| QA-01 | External automated harness | Initial module discovery ran zero tests. | Corrected module binding. Retest ran ten named cases, all passed. |
| QA-02 | Registration copy | The inherited checkbox refers to terms without showing text. | Replaced with a synthetic-only acknowledgement and matching validation. GUI text inspected. Automated unchecked rejection and checked registration passed. Human retest passed on 2026-12-27 for both states. See MQA-03 in the execution record. Closed. |
| QA-03 | Student heading, low | Code review found the phone heading read “Field”. | Changed to “Phone Number”. Real Tk heading assertion passed. AI-assisted GUI confirmed the heading and all ten digits after keyboard scrolling. Closed. |
| QA-04 | Keyboard row selection, high | Moving student highlight could leave a different row in the editor. Attendance used the same mouse-only binding. A fresh table also lacked a keyboard starting row. | Single selection, selection event binding and first arrow navigation added. GUI retest loaded the edited student and switched attendance dates and statuses correctly. Programmatic selection assertions passed. |
| QA-05 | Table readability, low | Revised name was clipped on the student results table. | Widened name, department and date columns where needed. Full revised name visible in both saved tables. Some columns require horizontal scrolling. |
| QA-06 | Attendance dialog focus, medium | After the unparented save alert the expected Tab sequence did not reach Date. Reopening the panel restored focus. | Attached alerts to Attendance. Duplicate warning retest used a native sheet and Shift+Tab returned to Date without reopening. AI-assisted GUI also verified Date and Status focus after a successful save. Closed. |
| QA-07 | Reduced viewport, medium | Controls outside the visible area required scrolling. Pointer drags could not be verified via desktop control. | Added automatic scrolling to focused panel controls. Tab reached lower and right controls and returned to the first field. Both scrollbar callbacks passed. Human retest confirmed all three scrollbars moved and status was readable. Outer-axis movement also logged. Closed. |
| QA-08 | Saved attendance roll, low | The 70-pixel column truncated nine-digit synthetic rolls. | Widened to 100. All nine digits visible on GUI retest. Date and status may require horizontal scrolling. Closed. |
| QA-09 | Keyboard access to columns | Off-screen columns lacked a reliable keyboard route in flat tables. | Bound Left and Right on focused tables. GUI verified student heading, return to name and saved status. All three table bindings and horizontal callbacks passed component checks. Mouse verification remains under QA-07. |
| QA-10 | Video startup | The first supervised OpenCV preview could not open. Cause unconfirmed. | Built-in AVFoundation video was verified for preview, cancel, reopen and live match through the local harness. The earlier wrapper did not cover the stock buttons. See the standard GUI follow-up below. |
| QA-11 | QA orchestration | A ready window closed after preview without starting enrollment. | Treated as unexecuted. A dedicated live-only launch completed under supervision. |
| QA-12 | Regression runner | Direct invocation skipped class fixtures and raised AttributeError in setup. | Used a unittest suite so class setup ran. Targeted simulated-camera desktop case passed. |

No confirmed data loss. Only the No branch of the live deletion prompt was exercised. A mocked SQL test is separate from live UI evidence.

## QA-10 resolution · 2026-12-27

**Closed for the tested built-in Mac camera.** The failed preview used the OpenCV AVFoundation adapter. Both old GUI actions used the OpenCV default index and immediately read frames without a startup check. The earlier evidence does not isolate a driver, permissions, index or timing cause. Training itself has no camera dependency.

Take image and Take attendance now share capture lifecycle management. macOS uses a video-only native AVFoundation session with an already authorized built-in default wide-angle camera. Incompatible defaults, unavailable permission, startup failure and missing frames produce errors. No automatic switch to another device is attempted. Other platforms retain OpenCV device zero. Tk preview handles Esc and window close. Zero matches produce no export. Enrollment defaults to one sample and buffers the batch until completion.

The revised standard controls passed supervised enrollment, training, recognition, CSV import and database persistence. See [execution results](execution-results.md). Windows routing and failure paths were simulated. Windows hardware and independent recognition accuracy remain unverified.
