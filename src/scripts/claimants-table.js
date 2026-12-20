const $ = (s) => document.querySelector(s);
const q = $('#q'), ind = $('#ind'), from = $('#from'), to = $('#to'), tbody = $('#rows'), fixed = $('#fixed'), status = $('#status');
const table = $('#ctable');
$('#filters').addEventListener('submit', (e) => e.preventDefault());
const Y1 = +table.dataset.y1;
const rows = [...tbody.querySelectorAll('tr')].map((tr) => ({ tr, name: tr.dataset.name, ind: tr.dataset.ind, y: JSON.parse(tr.dataset.y), ry: JSON.parse(tr.dataset.ry), first: tr.dataset.first, orig: +tr.querySelector('.rk').textContent, title: tr.querySelector('a').textContent }));
const frows = [...fixed.querySelectorAll('tr')].map((tr) => ({ tr, y: JSON.parse(tr.dataset.y) }));
let sortKey = 'n', sortDir = -1;
const count = (path, title) => { try { window.goatcounter && window.goatcounter.count && window.goatcounter.count({ path, title, event: true }); } catch (e) {} };
const sent = {};
const once = (k, t) => { if (!sent[k]) { sent[k] = 1; count(k, t); } };
const fmt = (n) => n.toLocaleString('en-US');
const sumY = (o, a, b) => Object.entries(o).reduce((s, [y, v]) => s + (+y >= a && +y <= b ? v : 0), 0);

function update() {
  let a = +from.value, b = +to.value;
  if (a > b) { [a, b] = [b, a]; }
  const text = q.value.trim().toLowerCase(), industry = ind.value;
  const full = a <= 2011 && b >= Y1;
  let shown = 0, total = 0;
  rows.forEach((r) => {
    r.n = sumY(r.y, a, b);
    r.repos = b < 2022 || !Object.keys(r.y).some((y) => +y >= Math.max(a, 2022) && +y <= b) ? null : sumY(r.ry, Math.max(a, 2022), b);
    r.visible = r.n > 0 && (!text || r.name.includes(text)) && (!industry || r.ind === industry);
  });
  const asc = {
    n: (x, y) => x.n - y.n, repos: (x, y) => (x.repos ?? -1) - (y.repos ?? -1), name: (x, y) => x.title.localeCompare(y.title),
    ind: (x, y) => x.ind.localeCompare(y.ind), first: (x, y) => (x.first < y.first ? -1 : x.first > y.first ? 1 : 0),
  }[sortKey];
  const order = rows.slice().sort((x, y) => sortDir * asc(x, y) || x.orig - y.orig);
  order.forEach((r) => {
    tbody.appendChild(r.tr);
    r.tr.hidden = !r.visible;
    if (r.visible) {
      shown++; total += r.n;
      r.tr.querySelector('.rk').textContent = shown;
      r.tr.querySelector('.cn').textContent = fmt(r.n);
      r.tr.querySelector('.cr').textContent = r.repos == null ? '\u2014' : fmt(r.repos);
    }
  });
  const showFixed = !text && !industry;
  frows.forEach((f) => { f.tr.hidden = !showFixed; const n = sumY(f.y, a, b); f.tr.querySelector('.cn').textContent = fmt(n); if (showFixed) total += n; });
  const period = full ? 'all years' : `${a}\u2013${b}`;
  status.textContent = `${shown} of ${rows.length} named claimants, ${period}. ${fmt(total)} notices in these rows.`;
}
q.addEventListener('input', () => { once('search-used', 'Claimant search used'); update(); });
[ind, from, to].forEach((el) => el.addEventListener('change', () => { once('filter-used', 'Claimant filter used'); update(); }));
$('#reset').addEventListener('click', () => { q.value = ''; ind.value = ''; from.value = from.options[0].value; to.value = to.options[0].value; sortKey = 'n'; sortDir = -1; setAria(); update(); });
function setAria() { table.querySelectorAll('th').forEach((th) => { const b = th.querySelector('[data-sort]'); if (b) { if (b.dataset.sort === sortKey) th.setAttribute('aria-sort', sortDir < 0 ? 'descending' : 'ascending'); else th.removeAttribute('aria-sort'); } }); }
table.querySelectorAll('[data-sort]').forEach((btn) => btn.addEventListener('click', () => {
  const k = btn.dataset.sort;
  if (k === sortKey) sortDir = -sortDir; else { sortKey = k; sortDir = (k === 'name' || k === 'ind' || k === 'first') ? 1 : -1; }
  setAria(); update();
}));
to.value = to.options[0].value; from.value = from.options[0].value;
update();
