"""Entry, exit and ticket endpoints (Form 2 + Form 3)."""
from typing import Literal
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from ..services import vehicles, tickets

router = APIRouter(prefix="/api", tags=["vehicles"])

class EntryIn(BaseModel):
    reg_no: str = Field(max_length=15); owner: str = Field(max_length=60)
    contact: str = Field(max_length=15); vtype: Literal["Car", "Bike", "Van"]

class ExitIn(BaseModel):
    record_id: int; method: Literal["Cash", "Card"]

def _bad(e): raise HTTPException(400, str(e))

@router.post("/entry")
def entry(d: EntryIn):
    try: return vehicles.check_in(d.reg_no, d.owner, d.contact, d.vtype)
    except ValueError as e: _bad(e)

@router.get("/tickets/{ticket_id}/qr")
def qr(ticket_id: str):
    return Response(tickets.qr_png(ticket_id), media_type="image/png")

@router.get("/exit/find")
def find(q: str):
    rec = vehicles.find_active(q)
    if not rec: raise HTTPException(404, "No active parking found for that ticket or vehicle.")
    return {**dict(rec), **vehicles.preview_bill(rec)}

@router.post("/exit")
def exit_(d: ExitIn):
    try: r = vehicles.check_out(d.record_id, d.method)
    except ValueError as e: _bad(e)
    return {**r, "receipt": tickets.receipt_text(r)}
