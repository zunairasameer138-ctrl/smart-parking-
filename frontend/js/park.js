function renderPark(el) {
  el.innerHTML = `<h2>Park a vehicle</h2><form id="f"><label>Registration number<input name="reg_no" required maxlength="15" placeholder="LEA-1234"></label>
    <label>Owner name<input name="owner" required maxlength="60"></label><label>Contact number<input name="contact" required inputmode="tel" placeholder="0300-1234567"></label>
    <label>Vehicle type<select name="vtype"><option>Car</option><option>Bike</option><option>Van</option></select></label>
    <button class="btn">Park vehicle</button></form><div id="out"></div><p class="note">Entry date and time are recorded automatically.</p>`;
  const out = el.querySelector('#out');
  el.querySelector('#f').onsubmit = async e => {
    e.preventDefault();
    try {
      const t = await api('/entry', 'POST', Object.fromEntries(new FormData(e.target)));
      out.innerHTML = `<div class="ticket"><img alt="QR code for ticket ${esc(t.ticket)}" src="/api/tickets/${encodeURIComponent(t.ticket)}/qr">
        <div><b>${esc(t.ticket)}</b><br>Vehicle ${esc(t.reg_no)}<br>Slot <b>${esc(t.slot)}</b><br>${esc(t.entry)}</div></div>`; e.target.reset();
    } catch (err) { msg(out, err.message, false); }
  };
}
