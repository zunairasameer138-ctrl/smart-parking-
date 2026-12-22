# Scope – Smart Parking (web version)
**Goal:** small, deployed, explainable parking manager. Software simulation only: no camera, plate reading or sensors.

## Phase 1 (this version) - all original features kept
Dashboard (stats, occupancy, revenue chart, recent) · vehicle entry with auto slot, duplicate and full checks, QR ticket · slot management (add, delete, maintenance) · exit with hourly billing, Cash/Card, receipt · history search + date filter + CSV · editable rates · landing page.

## Changes from the Tkinter version
Moved to web (FastAPI + HTML/JS) so it works on laptop and phone and can be deployed. Same business logic.

## Out of scope (v2)
Admin login, live camera counting and plate reading (the reference site does this in-browser with AI: too complex for this project), PostgreSQL, weekly report.
