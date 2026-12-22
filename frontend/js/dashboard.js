async function renderDashboard(el) {
  const d = await api('/dashboard'), s = d.summary, max = Math.max(1, ...d.by_day.map(x => x[1]));
  const card = (t, v, c = '') => `<div class="stat"><span>${t}</span><b style="color:${c}">${v}</b></div>`;
  el.innerHTML = `<h2>Dashboard</h2><div class="cards">
    ${card('Capacity', s.total)}${card('Available', s.available, 'var(--free)')}${card('Occupied', s.occupied, 'var(--busy)')}
    ${card('Maintenance', s.maintenance, 'var(--maint)')}${card('Revenue today', 'Rs ' + s.revenue_today, 'var(--acc)')}${card('In / Out today', s.entries_today + ' / ' + s.exits_today)}</div>
    <div class="two"><div class="box"><h3>Occupancy ${s.occupancy_pct}%</h3><div class="bar"><i style="width:${s.occupancy_pct}%"></i></div>
      ${Object.entries(d.totals).map(([k, v]) => `<p>${esc(k)}: <b>Rs ${v}</b></p>`).join('')}<p>Most used type: <b>${esc(d.top_type)}</b></p></div>
    <div class="box"><h3>Revenue by day (Rs)</h3><div class="chart">${d.by_day.map(([day, t]) => `<div>${t}<i style="height:${t / max * 100}%"></i>${esc(day)}</div>`).join('') || '<p>No payments yet.</p>'}</div></div></div>
    <div class="box" style="margin-top:14px"><h3>Recent activity</h3><div class="tablewrap"><table><tr><th>Ticket</th><th>Vehicle</th><th>Slot</th><th>Status</th></tr>
    ${d.recent.map(r => `<tr><td>${esc(r.ticket_id)}</td><td>${esc(r.reg_no)}</td><td>${esc(r.slot_no)}</td><td>${r.exit_time ? 'Exited' : 'Parked'}</td></tr>`).join('') || '<tr><td colspan=4>Nothing yet.</td></tr>'}</table></div></div>`;
}
