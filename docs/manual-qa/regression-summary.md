# Regression and release status

**2026-12-27 · Functional review accepted.** The [execution record](execution-results.md) preserves the original seven human passes and seven AI-assisted GUI passes. The human pointer retest and supervised live results are recorded separately.

## Automated evidence

| Run | Expected | Actual |
| --- | --- | --- |
| Earlier baseline | Complete offline and desktop suites | 19 offline and 10 desktop passed. See [validation](../validation.md). |
| Post-fix offline | Check unit, mocked, artificial pattern and privacy cases | 19 passed, zero failures or skips. No live camera. |
| Post-fix Tk and MySQL | DesktopDemo cases 00–06 and 09 | 8 passed, zero errors, failures or skips. Real widgets, database and TCP connection. Message boxes stubbed. Recognition panel and simulated capture cases 07–08 excluded from this rerun. |
| Targeted data verification | One edited student, two daily rows and identical CSV fields | Student count one on both online launches. Exactly two dates at 09:00:00, Present then Absent. Export matched all 12 input fields. |
| Shutdown | Private server exits after testing | Managed process exited. Neither socket nor PID file remained. |

The rerun covers 27 tests. Do not add it to the baseline. New assertions cover the acknowledgement, table heading, selected row values, leading zeros, two scrollbar callbacks and reduced geometry. The GUI session and integration suite added synthetic fixtures only. No database reinitialization or live deletion occurred. A disposable teacher was seeded for the GUI restart test. Its generated password existed only in memory outside the database verifier.

**MQA-03 / QA-02 human retest passed on 2026-12-27.** Unchecked submission produced the acknowledgement prompt. Checked submission with identical details succeeded.

## Additional targeted regression

AI-assisted GUI retests passed for fresh student creation, edit, roll search, phone heading, name visibility, attendance save and keyboard focus. Keyboard scrolling now reveals off-screen columns. The saved report also shows nine-digit rolls in full. Automated database verification and three real Tk table checks passed. These are supplemental checks, not another full suite run. See [evidence](evidence/README.md#targeted-retest-log).

## Supervised regression

- MQA-14 passed by participant observation. MQA-16 passed through a supervised built-in video preview. MQA-17 passed for a single controlled positive match and real database persistence. [Sanitized evidence](evidence/README.md#supervised-acceptance-log--2026-12-27) includes the unsuccessful startup and the later successful run.
- Six targeted offline tests passed. They covered single-face extraction and rejection of ambiguous inputs, scoped identification, daily export deduplication, generated LBPH patterns, missing model and invalid identifier handling. Two of these cases were added in this session.
- The selected desktop test for simulated input, real LBPH training and CSV transfer passed after correcting runner setup. It used generated texture, mocked video and detection, and isolated real MySQL. Earlier suite totals remain historical. No fresh full-suite or hosted CI result is claimed.

## Standard GUI regression · 2026-12-27

| Scope | Result | Method |
| --- | --- | --- |
| Offline compatibility and privacy | 14 passed | Five mocked camera cases, five related flow cases and four privacy tests. Covers platform routing, startup and read failure, decline, Esc, no match and daily duplicate prevention. |
| Desktop regression | 2 passed | Real Tk preview with simulated cancellation, plus generated texture, mocked capture and detection, real LBPH, isolated MySQL and CSV round trip. Physical access blocked. |
| Normal Mac GUI | Functional PASS | New enrollment, training, live match, confirmed CSV, selected-row import, save, duplicate rejection and independent SQL check. Participant and AI-assisted steps are distinguished in the [execution record](execution-results.md). |

These are targeted retests, not additive suite totals. No new full-suite run, physical Windows test or hosted CI run is claimed. The original 39-file inventory grew by two reviewed Python modules, camera.py and mac_camera.py. No new package is required.

## Release readiness

**MQA-18 accepted by the owner. Public exposure remains on hold.**

- The original AVFoundation wrapper evidence and the later normal Mac GUI result are separate. QA-10 is resolved for the tested configuration. The precise initial failure cause is unknown. macOS requires existing permission and a compatible built-in default camera. No external camera fallback was tested or enabled.
- One person, one label and one positive session do not establish general accuracy, false-accept or false-reject rates or resistance to spoofing. Physical Windows compatibility remains unverified. This is a demonstration only.
- No live sample, model, runtime credential or session export belongs in the candidate. Ordinary use keeps samples and models until separately managed. The supervised test used session-specific cleanup. The earlier illustrative screenshots predate recent UI changes.
- The new root includes the MIT license. A hosted workflow result applies only to its tested revision.
