# Documentation (update after each phase)
## Run
```
pip install -r requirements.txt
uvicorn backend.app.main:app --reload     # open http://127.0.0.1:8000
python tests_api.py
```
API docs: /docs. Billing: started hours count, min 1h; amount = first + (hours-1) x extra. Car 2h10m = Rs 140.
## Deploy (Render)
Push to GitHub -> New Web Service -> it reads render.yaml. Free tier resets SQLite on redeploy (fine for demo). Vercel cannot host this (serverless, no writable disk).
## Phase log
| Phase | Status |
|---|---|
| 1 Web app, all features | done, API tests pass |
| 2 Admin login, PostgreSQL | todo |
## Known limits
No login yet: anyone with the link can use it. Demo only.
