export const n0 = (x) => Number(x).toLocaleString('en-US');
export const pct = (a, b, d = 1) => (100 * a / b).toFixed(d) + '%';
const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
export const mon = (m) => MON[m - 1];
export const dateLong = (iso) => { const [y, m, d] = iso.split('-').map(Number); return `${mon(m)} ${d}, ${y}`; };
export const dateShort = (iso) => { const [, m, d] = iso.split('-').map(Number); return `${mon(m)} ${d}`; };
export const esc = (s) => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
