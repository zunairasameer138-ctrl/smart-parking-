function renderExit(el) {
  el.innerHTML = `<h2>Exit &amp; payment</h2><div class="row"><label>Ticket ID or vehicle number<input id="q" placeholder="PK-261222-0001 or LEA-1234"></label><button class="btn" id="find">Find</button></div><div id="out"></div>`;
  const out = el.querySelector('#out');
  el.querySelector('#find').onclick = async () => {
    try {
      const r = await api('/exit/find?q=' + encodeURIComponent(el.querySelector('#q').value));
      out.innerHTML = `<div class="box" style="margin-top:14px"><h3>${esc(r.reg_no)} · ${esc(r.owner)}</h3><p>Slot ${esc(r.slot_no)} · entered ${esc(r.entry_time)}</p>
        <p>Hours charged: <b>${r.hours}</b></p><p style="font-size:1.8rem">Amount due: <b style="color:var(--acc)">Rs ${r.amount}</b></p>
        <div class="row"><label>Payment<select id="m"><option>Cash</option><option>Card</option></select></label><button class="btn" id="pay">Collect payment</button></div></div>`;
      out.querySelector('#pay').onclick = async () => {
        try { const d = await api('/exit', 'POST', { record_id: r.id, method: out.querySelector('#m').value });
          out.innerHTML = `<div class="msg ok">Paid. Slot released.</div><pre>${esc(d.receipt)}</pre><button class="btn ghost" onclick="window.print()">Print receipt</button>`;
        } catch (e) { msg(out, e.message, false); } };
    } catch (e) { msg(out, e.message, false); }
  };
}
