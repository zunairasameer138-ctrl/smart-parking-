"""Vehicle entry (check-in) and exit (check-out + payment)."""
import re
from datetime import datetime
from ..database import connect
from .billing import calculate, FMT

def check_in(reg_no, owner, contact, vtype):
    reg_no, owner, contact = reg_no.strip().upper(), owner.strip(), contact.strip()
    if not (reg_no and owner and contact): raise ValueError("All fields are required.")
    if not re.fullmatch(r"[0-9+\- ]{7,15}", contact): raise ValueError("Enter a valid contact number.")
    con = connect()
    if con.execute("""SELECT 1 FROM parking_records r JOIN vehicles v ON v.id=r.vehicle_id
                      WHERE v.reg_no=? AND r.exit_time IS NULL""", (reg_no,)).fetchone():
        raise ValueError("This vehicle is already parked.")
    slot = con.execute("SELECT * FROM parking_slots WHERE vtype=? AND status='available' ORDER BY slot_no LIMIT 1", (vtype,)).fetchone()
    if not slot: raise ValueError(f"Parking is FULL for {vtype}s.")   # smart slot allocation = matching type, lowest number
    con.execute("""INSERT INTO vehicles(reg_no,owner,contact,vtype) VALUES(?,?,?,?)
                   ON CONFLICT(reg_no) DO UPDATE SET owner=excluded.owner, contact=excluded.contact, vtype=excluded.vtype""",
                (reg_no, owner, contact, vtype))
    vid = con.execute("SELECT id FROM vehicles WHERE reg_no=?", (reg_no,)).fetchone()["id"]
    now = datetime.now()
    ticket = f"PK-{now:%y%m%d}-{con.execute('SELECT COUNT(*)+1 FROM parking_records').fetchone()[0]:04d}"
    con.execute("INSERT INTO parking_records(ticket_id,vehicle_id,slot_id,entry_time) VALUES(?,?,?,?)",
                (ticket, vid, slot["id"], now.strftime(FMT)))
    con.execute("UPDATE parking_slots SET status='occupied' WHERE id=?", (slot["id"],))
    con.commit()
    return {"ticket": ticket, "reg_no": reg_no, "slot": slot["slot_no"], "entry": now.strftime(FMT)}

def find_active(query):
    q = query.strip().upper()
    return connect().execute("""SELECT r.*, v.reg_no, v.owner, v.vtype, s.slot_no FROM parking_records r
      JOIN vehicles v ON v.id=r.vehicle_id JOIN parking_slots s ON s.id=r.slot_id
      WHERE r.exit_time IS NULL AND (r.ticket_id=? OR v.reg_no=?)""", (q, q)).fetchone()

def preview_bill(record):
    con = connect()
    rate = con.execute("SELECT * FROM parking_rates WHERE vtype=?", (record["vtype"],)).fetchone()
    exit_ = datetime.now().strftime(FMT)
    hours, amount = calculate(rate["first_hour"], rate["extra_hour"], record["entry_time"], exit_)
    return {"exit": exit_, "hours": hours, "amount": amount}

def check_out(record_id, method):
    con = connect()
    rec = con.execute("""SELECT r.*, v.reg_no, v.vtype, s.slot_no FROM parking_records r JOIN vehicles v ON v.id=r.vehicle_id
                         JOIN parking_slots s ON s.id=r.slot_id WHERE r.id=? AND r.exit_time IS NULL""", (record_id,)).fetchone()
    if not rec: raise ValueError("Record not found or already closed.")
    bill = preview_bill(rec)
    con.execute("UPDATE parking_records SET exit_time=? WHERE id=?", (bill["exit"], record_id))
    con.execute("INSERT INTO payments(record_id,amount,method,paid_at) VALUES(?,?,?,?)", (record_id, bill["amount"], method, bill["exit"]))
    con.execute("UPDATE parking_slots SET status='available' WHERE id=?", (rec["slot_id"],))   # auto release
    con.commit()
    return {**bill, "ticket": rec["ticket_id"], "reg_no": rec["reg_no"], "slot": rec["slot_no"], "entry": rec["entry_time"], "method": method}
