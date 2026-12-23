"""API tests (no browser). Run: python tests_api.py"""
import os, tempfile
os.environ["PARKING_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from backend.app.main import app
c = TestClient(app); body = {"reg_no": "lea-1", "owner": "Ali", "contact": "0300-1234567", "vtype": "Car"}
t = c.post("/api/entry", json=body).json(); assert t["slot"] == "C1", t
assert c.post("/api/entry", json=body).status_code == 400            # duplicate blocked
assert c.get(f"/api/tickets/{t['ticket']}/qr").headers["content-type"] == "image/png"
f = c.get("/api/exit/find", params={"q": "LEA-1"}).json(); assert f["amount"] == 60
p = c.post("/api/exit", json={"record_id": f["id"], "method": "Cash"}).json(); assert "Rs. 60" in p["receipt"]
d = c.get("/api/dashboard").json(); assert d["summary"]["revenue_today"] == 60 and d["summary"]["available"] == 14
assert len(c.get("/api/history", params={"q": "lea"}).json()) == 1 and c.get("/api/history.csv").text.startswith("ticket_id")
assert c.put("/api/rates/Car", json={"first_hour": 70, "extra_hour": 45}).status_code == 200
assert c.post("/api/slots", json={"slot_no": "C1", "vtype": "Car"}).status_code == 400   # duplicate slot
assert c.get("/").status_code == 200 and c.get("/app.html").status_code == 200
health = c.get("/api/health")
assert health.status_code == 200 and health.json()["status"] == "ok", health.text
assert health.json()["db"] == "sqlite", health.json()
print("All API tests passed.")
