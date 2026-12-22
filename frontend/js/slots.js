async function renderSlots(el, selected = null) {
  const list = await api('/slots');
  el.innerHTML = `<h2>Parking slots</h2><div class="legend"><span>🟩 Available</span><span>🟥 Occupied</span><span>⬜ Maintenance</span></div>
    <div class="slots">${list.map(s => `<button class="slot ${s.status} ${s.id === selected ? 'sel' : ''}" data-id="${s.id}">${esc(s.slot_no)}<small>${esc(s.reg_no || s.status)}</small></button>`).join('')}</div>
    <div class="row"><button class="btn ghost" id="mt">Maintenance on/off</button><button class="btn danger" id="del">Delete slot</button></div>
    <h3 style="margin:26px 0 10px">Add a slot</h3><div class="row"><label>Slot no.<input id="no" maxlength="6" placeholder="C9"></label>
    <label>Type<select id="ty"><option>Car</option><option>Bike</option><option>Van</option></select></label><button class="btn" id="add">Add</button></div><div id="out"></div>`;
  const out = el.querySelector('#out'); let sel = selected;
  el.querySelectorAll('.slot').forEach(b => b.onclick = () => renderSlots(el, +b.dataset.id));
  const act = async (fn) => { try { await fn(); renderSlots(el); } catch (e) { msg(out, e.message, false); } };
  el.querySelector('#mt').onclick = () => sel ? act(() => api(`/slots/${sel}/maintenance`, 'POST')) : msg(out, 'Tap a slot first.', false);
  el.querySelector('#del').onclick = () => sel ? act(() => api(`/slots/${sel}`, 'DELETE')) : msg(out, 'Tap a slot first.', false);
  el.querySelector('#add').onclick = () => act(() => api('/slots', 'POST', { slot_no: el.querySelector('#no').value, vtype: el.querySelector('#ty').value }));
}
