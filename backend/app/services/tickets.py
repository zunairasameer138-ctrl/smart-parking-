"""QR image (bytes) and receipt text."""
import io, qrcode

def qr_png(ticket_id: str) -> bytes:
    buf = io.BytesIO(); qrcode.make(ticket_id).save(buf, format="PNG"); return buf.getvalue()

def receipt_text(r: dict) -> str:
    return (f"SMART PARKING\n{'-'*28}\nTicket : {r['ticket']}\nVehicle: {r['reg_no']}  Slot: {r['slot']}\n"
            f"Entry  : {r['entry']}\nExit   : {r['exit']}\nHours  : {r['hours']}\nPaid   : Rs. {r['amount']} ({r['method']})\n{'-'*28}\nThank you!")
