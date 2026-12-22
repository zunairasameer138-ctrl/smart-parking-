"""Slot management: list, add, delete, maintenance."""
from ..database import connect

def all_slots(con=None):
    con = con or connect()
    return con.execute("""SELECT s.*, v.reg_no FROM parking_slots s
      LEFT JOIN parking_records r ON r.slot_id=s.id AND r.exit_time IS NULL
      LEFT JOIN vehicles v ON v.id=r.vehicle_id ORDER BY s.slot_no""").fetchall()

def add_slot(slot_no, vtype):
    slot_no = slot_no.strip().upper()
    if not slot_no: raise ValueError("Slot number is required.")
    con = connect()
    try:
        con.execute("INSERT INTO parking_slots(slot_no,vtype) VALUES(?,?)", (slot_no, vtype)); con.commit()
    except Exception: raise ValueError(f"Slot {slot_no} already exists.")

def delete_slot(slot_id):
    con = connect()
    row = con.execute("SELECT status FROM parking_slots WHERE id=?", (slot_id,)).fetchone()
    if row["status"] == "occupied": raise ValueError("Cannot delete an occupied slot.")
    if con.execute("SELECT 1 FROM parking_records WHERE slot_id=?", (slot_id,)).fetchone():
        raise ValueError("Slot has history. Mark it under maintenance instead.")
    con.execute("DELETE FROM parking_slots WHERE id=?", (slot_id,)); con.commit()

def toggle_maintenance(slot_id):
    con = connect()
    row = con.execute("SELECT status FROM parking_slots WHERE id=?", (slot_id,)).fetchone()
    if row["status"] == "occupied": raise ValueError("Slot is occupied.")
    new = "available" if row["status"] == "maintenance" else "maintenance"
    con.execute("UPDATE parking_slots SET status=? WHERE id=?", (new, slot_id)); con.commit()
