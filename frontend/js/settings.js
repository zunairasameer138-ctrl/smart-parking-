async function renderSettings(el) {
  const rates = await api('/rates');
  el.innerHTML = `<h2>Parking rates (Rs)</h2><div class="form">${rates.map(r => `<div class="row"><b style="min-width:60px">${esc(r.vtype)}</b>
    <label>First hour<input type="number" min="0" data-t="${esc(r.vtype)}" data-k="first_hour" value="${r.first_hour}"></label>
    <label>Extra hour<input type="number" min="0" data-t="${esc(r.vtype)}" data-k="extra_hour" value="${r.extra_hour}"></label></div>`).join('')}
    <button class="btn" id="save">Save rates</button></div><div id="out"></div>`;
  el.querySelector('#save').onclick = async () => {
    try { for (const r of rates) { const g = k => +el.querySelector(`[data-t="${r.vtype}"][data-k="${k}"]`).value;
        await api('/rates/' + r.vtype, 'PUT', { first_hour: g('first_hour'), extra_hour: g('extra_hour') }); }
      msg(el.querySelector('#out'), 'Rates updated.', true);
    } catch (e) { msg(el.querySelector('#out'), e.message, false); }
  };
}
