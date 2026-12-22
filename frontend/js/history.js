async function renderHistory(el) {
  el.innerHTML = `<h2>Parking history</h2><div class="row"><label>Vehicle / ticket<input id="q"></label><label>Date<input id="d" type="date"></label>
    <button class="btn" id="go">Search</button><a class="btn ghost" id="csv" href="/api/history.csv">Export CSV</a></div><div id="t" style="margin-top:14px"></div>`;
  const run = async () => {
    const q = el.querySelector('#q').value, d = el.querySelector('#d').value, qs = `?q=${encodeURIComponent(q)}&date=${d}`;
    el.querySelector('#csv').href = '/api/history.csv' + qs;
    const rows = await api('/history' + qs);
    el.querySelector('#t').innerHTML = `<div class="tablewrap"><table><tr><th>Ticket</th><th>Vehicle</th><th>Type</th><th>Slot</th><th>Entry</th><th>Exit</th><th>Rs</th><th>Paid by</th></tr>
      ${rows.map(r => `<tr>${['ticket_id', 'reg_no', 'vtype', 'slot_no', 'entry_time', 'exit_time', 'amount', 'method'].map(k => `<td>${esc(r[k] ?? '-')}</td>`).join('')}</tr>`).join('') || '<tr><td colspan=8>No records.</td></tr>'}</table></div>`;
  };
  el.querySelector('#go').onclick = run; run();
}
