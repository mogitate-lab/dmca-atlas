import * as C from './charts.mjs';
import { n0, mon, pct } from './fmt.mjs';
import { yearly, monthly, claimants, industries, summary, YEARS, Y1, lastShort, yearLabel, events } from './data.mjs';

const lastYM = summary.last.slice(0, 7);

export function yearlyView({ key = 'notices', id = 'yearly' } = {}) {
  const data = yearly.map((y) => ({ label: String(y.year), value: y.notice, partial: y.year === Y1 }));
  return {
    key, label: 'Notices',
    charts: C.columns(data, { alt: `Column chart of takedown notices per year, ${YEARS[0]} to ${Y1}. Data table below.` }),
    after: `${Y1} is a partial year (files through ${lastShort}); its column is lighter with a dashed outline.`,
    table: { head: ['Year', 'Notices', 'Counter notices', 'Retractions', 'Reversals', 'Repositories (2022 on)'],
      rows: yearly.map((y) => [{ t: yearLabel(y.year), href: `/timeline/${y.year}/` }, n0(y.notice), n0(y.counter), n0(y.retraction), n0(y.reversal), y.repos == null ? { t: '\u2014', cls: 'ref' } : { t: n0(y.repos), cls: 'ref' }]) },
  };
}

export const yearlyTitle = `Takedown notices per year, ${YEARS[0]}\u2013${Y1} (${Y1} through ${lastShort})`;

function cellsFor(metric) {
  const cells = [];
  for (const y of YEARS) for (let m = 1; m <= 12; m++) {
    const ym = `${y}-${String(m).padStart(2, '0')}`;
    if (ym > lastYM) continue;
    if (metric === 'repos' && y < 2022) { cells.push({ y, m, v: null, hidden: true }); continue; }
    const rec = monthly[ym];
    cells.push({ y, m, v: rec ? (metric === 'notices' ? rec[0] : rec[1]) : 0 });
  }
  return cells;
}
const p95 = (arr) => { const a = arr.slice().sort((x, y) => x - y); return a[Math.floor(0.95 * (a.length - 1))]; };

export function heatViews({ both = true, id = 'heatmap' } = {}) {
  const cn = cellsFor('notices');
  const maxN = Math.max(...cn.map((c) => c.v));
  const mkTable = (cells, cap) => ({
    head: ['Year', ...Array.from({ length: 12 }, (_, i) => mon(i + 1)), 'Total'],
    rows: YEARS.map((y) => {
      const row = cells.filter((c) => c.y === y);
      const tot = row.every((c) => c.hidden) ? null : row.reduce((a, c) => a + (c.v || 0), 0);
      return [{ t: String(y), href: `/timeline/${y}/` }, ...Array.from({ length: 12 }, (_, i) => {
        const c = row.find((x) => x.m === i + 1);
        if (!c) return { t: '', cls: '' };
        if (c.v == null) return { t: '\u2014', cls: 'ref' };
        return { t: (cap && c.v > cap ? '\u2265 ' : '') + n0(c.v) };
      }), tot == null ? { t: '\u2014', cls: 'ref' } : n0(tot)];
    }),
  });
  const views = [{
    key: 'notices', label: 'Notices', ramp: `${n0(maxN)} notices in a month`,
    charts: C.heatmap(cn, { years: YEARS, max: maxN, id: id + 'n', alt: `Heat map of takedown notices per month, ${YEARS[0]} to ${Y1}. Data table below.` }),
    after: `Linear color scale from 0 to ${n0(maxN)}, the largest monthly count. ${mon(+lastYM.slice(5))} ${Y1} is a partial month (through ${lastShort}).`,
    table: mkTable(cn),
  }];
  if (both) {
    const cr = cellsFor('repos');
    const vals = cr.filter((c) => c.v != null).map((c) => c.v);
    const cap = p95(vals);
    const bigNotes = events.events.filter((e) => e.repos >= events.threshold).length;
    views.push({
      key: 'repos', label: 'Repositories (2022 on, reference)', ramp: `\u2265 ${n0(cap)} repositories in a month`,
      charts: C.heatmap(cr, { years: YEARS, max: cap, id: id + 'r', alt: `Heat map of repositories named in notices per month, 2022 to ${Y1}. Earlier years are not shown. Data table below.` }),
      after: `Repositories are counted from the notice text and GitHub's own note, and only for 2022 onward; earlier years are hatched because their counts are incomplete. The color scale is capped at the 95th percentile of months (${n0(cap)}); months above it are drawn at the darkest shade and marked \u2265 in the table. ${bigNotes} single notices processed against 5,000 or more repositories are listed under "Large single notices" below.`,
      table: mkTable(cr, cap),
    });
  }
  return views;
}

export function topView(n = 15) {
  const top = claimants.slice(0, n);
  return {
    key: 'top', label: 'Top claimants',
    charts: C.hbars(top.map((c) => ({ label: c.name, value: c.n, href: `/claimants/${c.id}/` })), { alt: `Bar chart of the ${n} claimants with the most notices. Data table below.` }),
    table: { head: ['Claimant', 'Notices', 'Industry'], numeric: false, rows: top.map((c) => [{ t: c.name, href: `/claimants/${c.id}/` }, { t: n0(c.n), cls: 'num' }, c.industry]) },
  };
}

export const IND_TOP = industries.slice(0, 7).map((d) => d.name);
export const IND_GROUPS = [...IND_TOP, 'All other classified industries'];
export const IND_LEGEND = IND_GROUPS.map((g, i) => ({ label: g, color: C.IND_COLORS[i] }));
export function industryStack() {
  const rows = [];
  for (const y of YEARS) {
    const acc = Object.fromEntries(IND_GROUPS.map((g) => [g, 0]));
    for (const d of industries) { const v = d.years[String(y)] || 0; acc[IND_TOP.includes(d.name) ? d.name : 'All other classified industries'] += v; }
    for (const g of IND_GROUPS) rows.push({ label: String(y), group: g, value: acc[g] });
  }
  return {
    key: 'stack', label: 'By year', legend: IND_LEGEND,
    sub: `Top 100 claimants only (${n0(summary.named_notices)} of ${n0(summary.notices)} notices, ${pct(summary.named_notices, summary.notices)})`,
    charts: C.stacked(rows, { labels: YEARS.map(String), groups: IND_GROUPS, colors: C.IND_COLORS, alt: 'Stacked column chart of notices per year by industry, top 100 claimants only. Data table below.' }),
    table: { head: ['Year', ...IND_GROUPS], rows: YEARS.map((y) => [String(y), ...IND_GROUPS.map((g) => n0(rows.find((r) => r.label === String(y) && r.group === g).value))]) },
  };
}
