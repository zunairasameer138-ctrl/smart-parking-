"""Slot management endpoints."""
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from ..services import slots

router = APIRouter(prefix="/api/slots", tags=["slots"])

class SlotIn(BaseModel):
    slot_no: str = Field(max_length=6); vtype: Literal["Car", "Bike", "Van"]

def _run(fn, *a):
    try: return fn(*a) or {"ok": True}
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("")
def list_slots(): return [dict(r) for r in slots.all_slots()]

@router.post("")
def add(d: SlotIn): return _run(slots.add_slot, d.slot_no, d.vtype)

@router.post("/{slot_id}/maintenance")
def maintenance(slot_id: int): return _run(slots.toggle_maintenance, slot_id)

@router.delete("/{slot_id}")
def delete(slot_id: int): return _run(slots.delete_slot, slot_id)
