// View toggles and "Save image" (SVG -> PNG in the browser; nothing is sent anywhere).
const SITE_NAME = document.documentElement.dataset.site || 'DMCA Atlas';
const SITE_URL = document.documentElement.dataset.url || location.origin;
const count = (path, title) => { try { window.goatcounter && window.goatcounter.count && window.goatcounter.count({ path, title: title || path, event: true }); } catch (e) {} };

document.querySelectorAll('figure.chart').forEach((fig) => {
  const btns = fig.querySelectorAll('[data-view-btn]');
  btns.forEach((b) => b.addEventListener('click', () => {
    btns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    fig.querySelectorAll('.view').forEach((v) => { v.hidden = v.dataset.view !== b.dataset.viewBtn; });
    document.dispatchEvent(new CustomEvent('chart-view', { detail: { id: fig.dataset.chart, view: b.dataset.viewBtn } }));
  }));
  fig.querySelectorAll('details.dt').forEach((d) => d.addEventListener('toggle', () => { if (d.open) count('table-opened', 'Data table opened'); }));
  fig.querySelectorAll('[data-save]').forEach((b) => b.addEventListener('click', () => save(fig, b.dataset.save)));
});

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function save(fig, size) {
  const [W, H] = size.split('x').map(Number);
  const view = [...fig.querySelectorAll('.view')].find((v) => !v.hidden);
  const svg = view.querySelector(W === H ? '.plot-narrow svg' : '.plot-wide svg');
  const vb = svg.viewBox.baseVal;
  const pad = Math.round(W * 0.04);
  const title = fig.dataset.title;
  const sub = view.dataset.sub || fig.dataset.sub || '';
  const legend = view.dataset.legend ? JSON.parse(view.dataset.legend) : [];
  const tSize = W === H ? 40 : 44;
  // title (wrapped)
  const words = title.split(' '); const lines = []; let cur = '';
  const maxChars = Math.floor((W - 2 * pad) / (tSize * 0.52));
  words.forEach((w) => { if ((cur + ' ' + w).trim().length > maxChars) { lines.push(cur); cur = w; } else cur = (cur + ' ' + w).trim(); });
  if (cur) lines.push(cur);
  let y = pad + tSize; let head = '';
  lines.forEach((l) => { head += `<text x="${pad}" y="${y}" font-size="${tSize}" font-weight="700" fill="#1f2328">${esc(l)}</text>`; y += tSize * 1.2; });
  if (sub) { head += `<text x="${pad}" y="${y - tSize * 0.2}" font-size="26" fill="#5b6470">${esc(sub.slice(0, Math.floor((W - 2 * pad) / 13)))}</text>`; y += 30; }
  let lx = pad; let ly = y + 6;
  legend.forEach((l) => { const w = 40 + l.label.length * 13; if (lx + w > W - pad) { lx = pad; ly += 34; } head += `<rect x="${lx}" y="${ly - 16}" width="20" height="20" fill="${l.color}"/><text x="${lx + 28}" y="${ly}" font-size="22" fill="#1f2328">${esc(l.label)}</text>`; lx += w; });
  if (legend.length) y = ly + 24;
  const top = y + 10, bottom = H - pad - 56;
  const s = Math.min((W - 2 * pad) / vb.width, (bottom - top) / vb.height);
  const tx = pad + (W - 2 * pad - vb.width * s) / 2;
  const inner = new XMLSerializer().serializeToString(svg);
  const foot = `<text x="${pad}" y="${H - pad - 22}" font-size="24" fill="#5b6470">Source: github/dmca, analysis by ${esc(SITE_NAME)}</text><text x="${pad}" y="${H - pad + 8}" font-size="24" font-weight="600" fill="#1f5fa8">${esc(SITE_URL.replace(/^https?:\/\//, ''))}</text>`;
  const out = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Inter Variable, Inter, system-ui, Arial, sans-serif"><rect width="${W}" height="${H}" fill="#fff"/>${head}<g transform="translate(${tx} ${top}) scale(${s})">${inner}</g>${foot}</svg>`;
  const img = new Image();
  img.onload = () => {
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    c.getContext('2d').drawImage(img, 0, 0, W, H);
    c.toBlob((blob) => {
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = `${fig.dataset.chart || 'chart'}-${W}x${H}.png`; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }, 'image/png');
  };
  img.onerror = () => alert('The image could not be created in this browser.');
  img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(out);
}
