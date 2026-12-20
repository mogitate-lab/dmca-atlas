// Build-time chart rendering: Observable Plot -> static SVG strings (no client-side chart code).
import * as Plot from '@observablehq/plot';
import { JSDOM } from 'jsdom';
import { mon, n0 } from './fmt.mjs';

const dom = new JSDOM('<!doctype html><html><body></body></html>');
const document = dom.window.document;

export const WIDE = 800, NARROW = 380;
export const BLUE = '#1f5fa8', LIGHT = '#8fb4dc', GRAY = '#6b7280';
export const IND_COLORS = ['#0072B2', '#E69F00', '#009E73', '#D55E00', '#CC79A7', '#56B4E9', '#7b5ea7', '#8a8f98'];
const FONT = 'Inter Variable, Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif';

function render(opts, { alt, defs = '' } = {}) {
  const svg = Plot.plot({ document, ...opts, style: { fontFamily: FONT, fontSize: '12px', background: 'transparent', color: '#1f2328', overflow: 'visible', ...(opts.style || {}) } });
  svg.setAttribute('role', 'img');
  if (alt) svg.setAttribute('aria-label', alt);
  let s = svg.outerHTML;
  // inner <g aria-label> are not valid on presentational children of role=img; keep only the root label
  s = s.replace(/^(<svg[^>]*>)([\s\S]*)$/, (m, a, b) => a + b.replace(/ aria-label="[^"]*"/g, ''));
  if (defs) s = s.replace(/^(<svg[^>]*>)/, `$1<defs>${defs}</defs>`);
  return s;
}
const hatch = (id) => `<pattern id="${id}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#f3f4f6"/><line x1="0" y1="0" x2="0" y2="6" stroke="#b6bcc6" stroke-width="2"/></pattern>`;
const short = (s, max) => (s.length > max ? s.replace(/\s*\([^)]*\)/, '') : s);

/** Vertical columns. data: [{label, value, partial?}] */
export function columns(data, { alt, yLabel = 'Notices', noteX, labels = true } = {}) {
  const mk = (w, narrow) => render({
    width: w, height: narrow ? 260 : 320, marginLeft: narrow ? 40 : 52, marginBottom: 34, marginTop: 30,
    x: { domain: data.map((d) => d.label), label: null, tickFormat: narrow ? (l) => (/^\d{4}/.test(l) ? "'" + l.slice(2, 4) : l.slice(0, 3)) : (l) => l, tickSize: 0 },
    y: { grid: true, label: yLabel, nice: true, tickFormat: narrow ? 's' : undefined },
    marks: [
      Plot.barY(data.filter((d) => !d.partial), { x: 'label', y: 'value', fill: BLUE, inset: narrow ? 1 : 3 }),
      Plot.barY(data.filter((d) => d.partial), { x: 'label', y: 'value', fill: LIGHT, stroke: BLUE, strokeDasharray: '4 3', strokeWidth: 1.5, inset: narrow ? 1 : 3 }),
      ...(labels && !narrow ? [Plot.text(data, { x: 'label', y: 'value', text: (d) => n0(d.value), dy: -7, fontSize: 10.5, fill: '#374151' })] : []),
      Plot.ruleY([0]),
    ],
  }, { alt });
  return { wide: mk(WIDE, false), narrow: mk(NARROW, true) };
}

/** Horizontal bars with optional links. data: [{label, value, href?}] */
export function hbars(data, { alt, xLabel = 'Notices', color = BLUE } = {}) {
  const mk = (w, narrow) => {
    const lab = (d) => short(d.label, narrow ? 20 : 32);
    return render({
      width: w, height: 40 + data.length * (narrow ? 22 : 24), marginLeft: narrow ? 128 : 190, marginRight: 46, marginTop: 24, marginBottom: 6,
      x: { axis: 'top', label: null, grid: true, nice: true, ticks: narrow ? 4 : 6, tickFormat: narrow ? 's' : undefined },
      y: { domain: data.map(lab), label: null, tickSize: 0 },
      marks: [
        Plot.barX(data, { y: lab, x: 'value', fill: color, href: 'href', insetTop: 2, insetBottom: 2, title: (d) => `${d.label}: ${n0(d.value)}` }),
        Plot.text(data, { y: lab, x: 'value', text: (d) => n0(d.value), dx: 4, textAnchor: 'start', fontSize: 11, fill: '#374151' }),
        Plot.ruleX([0]),
      ],
    }, { alt });
  };
  return { wide: mk(WIDE, false), narrow: mk(NARROW, true) };
}

/** Year x month heat map. cells: [{y, m, v}] v=null => not shown (hatched). */
export function heatmap(cells, { years, alt, max, clampNote, id = 'h' } = {}) {
  const mk = (w, narrow) => {
    const shown = cells.filter((c) => c.v != null), hidden = cells.filter((c) => c.v == null && c.hidden);
    const hid = `${id}-${narrow ? 'n' : 'w'}`;
    const marks = [
      Plot.cell(shown, { x: 'm', y: 'y', fill: 'v', inset: 0.6, title: (d) => `${mon(d.m)} ${d.y}: ${n0(d.v)}` }),
    ];
    if (hidden.length) {
      marks.push(Plot.cell(hidden, { x: 'm', y: 'y', fill: `url(#${hid})`, inset: 0.6 }));
      const t = narrow ? 'not shown: incomplete' : 'not shown: incomplete before 2022';
      const nHidden = years.filter((y) => hidden.some((c) => c.y === y)).length;
      const dy = -Math.round(((years.length - nHidden) / 2) * (narrow ? 19 : 22));
      marks.push(Plot.text([t], { frameAnchor: 'middle', dy, stroke: 'white', strokeWidth: 6, strokeLinejoin: 'round', fontSize: 12, fontWeight: 600 }));
      marks.push(Plot.text([t], { frameAnchor: 'middle', dy, fontSize: 12, fontWeight: 600, fill: '#374151' }));
    }
    return render({
      width: w, height: 60 + years.length * (narrow ? 19 : 22), marginLeft: 42, marginTop: 26, marginBottom: 4, marginRight: 4,
      x: { domain: d3range(12), axis: 'top', label: null, tickFormat: (m) => (narrow ? mon(m)[0] : mon(m)), tickSize: 0 },
      y: { domain: years, label: null, tickSize: 0 },
      color: { type: 'linear', scheme: 'blues', domain: [0, max], clamp: true },
      marks,
    }, { alt, defs: hidden.length ? hatch(hid) : '' });
  };
  return { wide: mk(WIDE, false), narrow: mk(NARROW, true) };
}
const d3range = (n) => Array.from({ length: n }, (_, i) => i + 1);

/** Stacked columns. rows: [{label, group, value}] */
export function stacked(rows, { labels, groups, colors, alt, yLabel = 'Notices' }) {
  const mk = (w, narrow) => render({
    width: w, height: narrow ? 280 : 340, marginLeft: narrow ? 40 : 52, marginBottom: 34, marginTop: 30,
    x: { domain: labels, label: null, tickSize: 0, tickFormat: narrow ? (l) => "'" + String(l).slice(2) : undefined },
    y: { grid: true, label: yLabel, nice: true, tickFormat: narrow ? 's' : undefined },
    color: { domain: groups, range: colors },
    marks: [Plot.barY(rows, { x: 'label', y: 'value', fill: 'group', order: groups.slice().reverse(), reverse: false, inset: narrow ? 1 : 2, title: (d) => `${d.label}, ${d.group}: ${n0(d.value)}` }), Plot.ruleY([0])],
  }, { alt });
  return { wide: mk(WIDE, false), narrow: mk(NARROW, true) };
}
