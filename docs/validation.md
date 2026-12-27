# Candidate validation

The verified candidate was originally tested as a standalone source export. This release uses a fresh history. The desktop UI uses programmatic graphics and local help text. The detector comes from the OpenCV dependency. The 42-file snapshot excludes legacy databases, captures, labelled models, contact pages and artwork.

## Verification environment

Python 3.11 with Tk on Apple Silicon, OpenCV Contrib and MySQL 8.4.13 over loopback port 3307. The existing Python installation and compatible library binaries were reused read-only. A separate private data directory and newly generated credentials were used. The server's library override applied only to the child server. A fresh setup verified one placeholder teacher, two students, two attendance rows and restricted application grants. Desktop tests add synthetic data.

## Original verification evidence

| Scope | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Offline tests, including privacy controls | 19 | 0 | 0 |
| Desktop integration tests | 10 | 0 | 0 |
| Total | 29 | 0 | 0 |

Real operations included database bootstrap and TCP connections, registration, duplicate rejection, reset, authentication, dashboard navigation, roster changes, date-specific attendance updates, synthetic LBPH training and prediction, CSV import and export, and logout. Tests drove Tk's event queue programmatically and stubbed blocking dialogs. Artificial image textures and simulated detections replaced human faces and camera hardware. Destructive database operations were not performed on existing records.

An early run of the external QA wrapper discovered no tests. It was excluded. Binding the desktop test module as the main module produced ten named passing results. Hosted checks passed on the prior polish revision. The new root requires a separate run.

The [post-fix regression](manual-qa/regression-summary.md) reran 19 offline and eight selected desktop tests successfully. The remaining two desktop tests were outside this camera-free regression. GUI observations and human acceptance are recorded separately.

The privacy guard validates staged paths and blob content in the existing Git checkout. For a standalone export it checks files on disk. Keep runtimes and unredacted artifacts outside the release inventory. The guard checks an exact file set, suspicious paths and content patterns, Python syntax and screenshot metadata. It cannot verify identity, consent, legal clearance or secret reuse. Review any later change before publishing.

[Manual execution](manual-qa/execution-results.md) · [Defects](manual-qa/defect-log.md) · [Regression summary](manual-qa/regression-summary.md)

## Supervised follow-up

A single consenting participant completed a controlled video integration using the candidate processing functions and an ephemeral local wrapper. The first OpenCV open failed. The built-in AVFoundation path worked. The [readiness report](manual-qa/regression-summary.md) explains the narrower functional result, targeted regression and privacy limits. The original benchmark above is historical.

## Standard GUI follow-up

A later separately authorized test passed through the application’s actual Take image, Train model, Take attendance, Import CSV and Save row buttons on the built-in Mac camera. A second save was rejected and an independent MySQL read confirmed a single correct result. The test used a fresh temporary runtime and removed its biometric files. See [methods and limitations](manual-qa/regression-summary.md). No claim is made about performance on unrelated people or devices.

## Prior integration checks

Local verification passed 28 offline tests on the integrated code, including index mode, invalid entry and complete inventory checks. The workflow YAML, branch trigger and read-only permissions were checked locally. This is not hosted CI evidence. The five earlier screenshots were reviewed again. They show empty account forms, a dashboard and fictional fixtures. Their older wording and column layout are documented in the README.
