"""Parking rates (Settings)."""
from typing import Literal
from fastapi import APIRouter
from pydantic import BaseModel, Field
from ..database import connect

router = APIRouter(prefix="/api/rates", tags=["settings"])

class RateIn(BaseModel):
    first_hour: int = Field(ge=0, le=100000); extra_hour: int = Field(ge=0, le=100000)

@router.get("")
def rates(): return [dict(r) for r in connect().execute("SELECT * FROM parking_rates ORDER BY vtype")]

@router.put("/{vtype}")
def update(vtype: Literal["Car", "Bike", "Van"], d: RateIn):
    con = connect(); con.execute("UPDATE parking_rates SET first_hour=?, extra_hour=? WHERE vtype=?", (d.first_hour, d.extra_hour, vtype)); con.commit()
    return {"ok": True}
