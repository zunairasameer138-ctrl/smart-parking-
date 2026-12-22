const views = { dashboard: renderDashboard, park: renderPark, slots: renderSlots, exit: renderExit, history: renderHistory, settings: renderSettings };
const panel = document.getElementById('panel');
async function show(name) {
  document.querySelectorAll('.tab').forEach(t => t.setAttribute('aria-selected', t.dataset.tab === name));
  location.hash = name;
  try {
    await views[name](panel);
  } catch (err) {
    panel.innerHTML = `<div class="msg err">${esc(err && err.message ? err.message : 'Could not load. Check your connection.')}</div>`;
  }
}
document.querySelectorAll('.tab').forEach(t => t.onclick = () => show(t.dataset.tab));
show(views[location.hash.slice(1)] ? location.hash.slice(1) : 'dashboard');
