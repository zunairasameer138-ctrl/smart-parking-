# Architecture
```
Browser (HTML/CSS/JS) --/api--> FastAPI routers --> services (logic) --> database.py --> SQLite
```
```
smart_parking_web/
├── backend/app/
│   ├── main.py  config.py  database.py      # start, settings, 6 tables
│   ├── routers/   vehicles · slots · reports · settings   # HTTP only
│   └── services/  billing · vehicles · slots · reports · tickets   # business rules
├── frontend/  index.html (landing) · app.html (dashboard)
│   ├── css/style.css
│   └── js/  api · dashboard · park · slots · exit · history · settings · main · landing
├── docs/  scope · architecture · documentation
├── tests_api.py  requirements.txt  render.yaml
```
Router receives request -> service decides -> database stores. Frontend shows data and escapes all user text (XSS safety).
ER: Vehicles 1-N Parking_Records N-1 Parking_Slots; Parking_Records 1-1 Payments; Parking_Rates per type; Admin separate.
