"""Dashboard numbers, history search, CSV export."""
import csv
import io
from fastapi import APIRouter
from fastapi.responses import Response
from ..database import connect
from ..services import reports

router = APIRouter(prefix="/api", tags=["reports"])


@router.get("/dashboard")
def dashboard():
    con = connect()
    try:
        return {
            "summary": reports.summary(con=con),
            "totals": reports.revenue_totals(con=con),
            "by_day": reports.revenue_by_day(con=con),
            "top_type": reports.top_vehicle_type(con=con),
            "recent": [dict(r) for r in reports.recent(con=con)],
        }
    finally:
        con.close()


@router.get("/history")
def history(q: str = "", date: str = ""):
    return [dict(r) for r in reports.history(q, date)]


@router.get("/history.csv")
def history_csv(q: str = "", date: str = ""):
    rows = reports.history(q, date)
    out = io.StringIO()
    w = csv.writer(out)
    if rows:
        w.writerow(rows[0].keys())
        w.writerows([tuple(r) for r in rows])
    return Response(
        out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=parking_history.csv"},
    )
