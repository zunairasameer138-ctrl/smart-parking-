"""Numbers for dashboard, history and reports, plus CSV export."""
import csv
from datetime import datetime, timedelta
from ..database import connect
from ..config import EXPORTS

def summary():
    con = connect(); today = datetime.now().strftime("%Y-%m-%d")
    c = lambda sql, *a: con.execute(sql, a).fetchone()[0]
    total = c("SELECT COUNT(*) FROM parking_slots")
    occ = c("SELECT COUNT(*) FROM parking_slots WHERE status='occupied'")
    return {"total": total, "occupied": occ, "maintenance": c("SELECT COUNT(*) FROM parking_slots WHERE status='maintenance'"),
            "available": c("SELECT COUNT(*) FROM parking_slots WHERE status='available'"),
            "revenue_today": c("SELECT COALESCE(SUM(amount),0) FROM payments WHERE paid_at LIKE ?", today + "%"),
            "entries_today": c("SELECT COUNT(*) FROM parking_records WHERE entry_time LIKE ?", today + "%"),
            "exits_today": c("SELECT COUNT(*) FROM parking_records WHERE exit_time LIKE ?", today + "%"),
            "occupancy_pct": round(occ * 100 / total) if total else 0}

def revenue_by_day(days=7):
    rows = connect().execute("SELECT substr(paid_at,1,10) d, SUM(amount) t FROM payments GROUP BY d ORDER BY d DESC LIMIT ?", (days,)).fetchall()
    return [(r["d"][5:], r["t"]) for r in reversed(rows)]

def revenue_totals():
    con = connect()
    today = datetime.now().date()
    q = lambda cutoff: con.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE paid_at >= ?", (cutoff,)).fetchone()[0]
    return {
        "Today": q(today.strftime("%Y-%m-%d")),
        "Last 7 days": q((today - timedelta(days=6)).strftime("%Y-%m-%d")),
        "This month": q(today.replace(day=1).strftime("%Y-%m-%d")),
    }

def top_vehicle_type():
    r = connect().execute("""SELECT v.vtype, COUNT(*) n FROM parking_records p JOIN vehicles v ON v.id=p.vehicle_id
                             GROUP BY v.vtype ORDER BY n DESC LIMIT 1""").fetchone()
    return r["vtype"] if r else "-"

def recent(limit=8):
    return connect().execute("""SELECT r.ticket_id, v.reg_no, s.slot_no, r.entry_time, r.exit_time FROM parking_records r
      JOIN vehicles v ON v.id=r.vehicle_id JOIN parking_slots s ON s.id=r.slot_id ORDER BY r.id DESC LIMIT ?""", (limit,)).fetchall()

def history(query="", date=""):
    return connect().execute("""SELECT r.ticket_id, v.reg_no, v.vtype, s.slot_no, r.entry_time, r.exit_time, p.amount, p.method
      FROM parking_records r JOIN vehicles v ON v.id=r.vehicle_id JOIN parking_slots s ON s.id=r.slot_id
      LEFT JOIN payments p ON p.record_id=r.id
      WHERE (r.ticket_id LIKE ? OR v.reg_no LIKE ?) AND r.entry_time LIKE ? ORDER BY r.id DESC""",
      (f"%{query.strip().upper()}%",) * 2 + (f"{date.strip()}%",)).fetchall()

def export_csv(rows, name="report"):
    EXPORTS.mkdir(exist_ok=True)
    path = EXPORTS / f"{name}_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        if rows: w.writerow(rows[0].keys()); w.writerows([tuple(r) for r in rows])
    return path
