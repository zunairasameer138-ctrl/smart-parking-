"""Numbers for dashboard, history and reports, plus CSV export."""
import csv
from datetime import datetime, timedelta
from ..database import connect
from ..config import EXPORTS


def summary(con=None):
    own = con is None
    con = con or connect()
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        like = today + "%"
        s = con.execute(
            "SELECT COUNT(*), "
            "COALESCE(SUM(CASE WHEN status='occupied' THEN 1 ELSE 0 END),0), "
            "COALESCE(SUM(CASE WHEN status='maintenance' THEN 1 ELSE 0 END),0), "
            "COALESCE(SUM(CASE WHEN status='available' THEN 1 ELSE 0 END),0) "
            "FROM parking_slots"
        ).fetchone()
        r = con.execute(
            "SELECT COALESCE(SUM(CASE WHEN entry_time LIKE ? THEN 1 ELSE 0 END),0), "
            "COALESCE(SUM(CASE WHEN exit_time LIKE ? THEN 1 ELSE 0 END),0) "
            "FROM parking_records",
            (like, like),
        ).fetchone()
        rev = con.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE paid_at LIKE ?", (like,)).fetchone()[0]
        total, occ, maint, avail = s[0], s[1], s[2], s[3]
        return {
            "total": total, "occupied": occ, "maintenance": maint, "available": avail,
            "revenue_today": rev, "entries_today": r[0], "exits_today": r[1],
            "occupancy_pct": round(occ * 100 / total) if total else 0,
        }
    finally:
        if own:
            con.close()


def revenue_by_day(days=7, con=None):
    own = con is None
    con = con or connect()
    try:
        rows = con.execute(
            "SELECT substr(paid_at,1,10) d, SUM(amount) t FROM payments GROUP BY d ORDER BY d DESC LIMIT ?",
            (days,),
        ).fetchall()
        return [(r["d"][5:], r["t"]) for r in reversed(rows)]
    finally:
        if own:
            con.close()


def revenue_totals(con=None):
    own = con is None
    con = con or connect()
    try:
        today = datetime.now().date()
        d_today = today.strftime("%Y-%m-%d")
        d_week = (today - timedelta(days=6)).strftime("%Y-%m-%d")
        d_month = today.replace(day=1).strftime("%Y-%m-%d")
        row = con.execute(
            "SELECT COALESCE(SUM(CASE WHEN paid_at >= ? THEN amount ELSE 0 END),0), "
            "COALESCE(SUM(CASE WHEN paid_at >= ? THEN amount ELSE 0 END),0), "
            "COALESCE(SUM(CASE WHEN paid_at >= ? THEN amount ELSE 0 END),0) "
            "FROM payments WHERE paid_at >= ?",
            (d_today, d_week, d_month, min(d_week, d_month)),
        ).fetchone()
        return {"Today": row[0], "Last 7 days": row[1], "This month": row[2]}
    finally:
        if own:
            con.close()


def top_vehicle_type(con=None):
    own = con is None
    con = con or connect()
    try:
        r = con.execute(
            "SELECT v.vtype, COUNT(*) n FROM parking_records p JOIN vehicles v ON v.id=p.vehicle_id "
            "GROUP BY v.vtype ORDER BY n DESC LIMIT 1"
        ).fetchone()
        return r["vtype"] if r else "-"
    finally:
        if own:
            con.close()


def recent(limit=8, con=None):
    own = con is None
    con = con or connect()
    try:
        return con.execute(
            "SELECT r.ticket_id, v.reg_no, s.slot_no, r.entry_time, r.exit_time FROM parking_records r "
            "JOIN vehicles v ON v.id=r.vehicle_id JOIN parking_slots s ON s.id=r.slot_id ORDER BY r.id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    finally:
        if own:
            con.close()


def history(query="", date=""):
    con = connect()
    try:
        return con.execute(
            "SELECT r.ticket_id, v.reg_no, v.vtype, s.slot_no, r.entry_time, r.exit_time, p.amount, p.method "
            "FROM parking_records r JOIN vehicles v ON v.id=r.vehicle_id JOIN parking_slots s ON s.id=r.slot_id "
            "LEFT JOIN payments p ON p.record_id=r.id "
            "WHERE (r.ticket_id LIKE ? OR v.reg_no LIKE ?) AND r.entry_time LIKE ? ORDER BY r.id DESC",
            (f"%{query.strip().upper()}%",) * 2 + (f"{date.strip()}%",),
        ).fetchall()
    finally:
        con.close()


def export_csv(rows, name="report"):
    EXPORTS.mkdir(exist_ok=True)
    path = EXPORTS / f"{name}_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        if rows:
            w.writerow(rows[0].keys())
            w.writerows([tuple(r) for r in rows])
    return path
