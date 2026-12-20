// Generates public/og.png (1600x900, X "summary_large_image"). Needs google-chrome (CHROME_PATH) and playwright-core.
import * as Plot from '@observablehq/plot';
import { JSDOM } from 'jsdom';
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import { SITE } from '../src/config.mjs';
import yearly from '../src/data/yearly.json' with { type: 'json' };
import summary from '../src/data/summary.json' with { type: 'json' };

const document = new JSDOM('').window.document;
const data = yearly.map((y) => ({ year: String(y.year), n: y.notice, partial: y.year === yearly.at(-1).year }));
const svg = Plot.plot({
  document, width: 1440, height: 470, marginLeft: 56, marginBottom: 36, marginTop: 30,
  style: { fontFamily: 'Inter Variable, Inter, Arial, sans-serif', fontSize: '22px', background: 'transparent', color: '#1f2328' },
  x: { domain: data.map((d) => d.year), label: null, tickSize: 0 }, y: { grid: true, label: null, nice: true, tickFormat: 's' },
  marks: [Plot.barY(data.filter((d) => !d.partial), { x: 'year', y: 'n', fill: '#1f5fa8', inset: 5 }), Plot.barY(data.filter((d) => d.partial), { x: 'year', y: 'n', fill: '#8fb4dc', stroke: '#1f5fa8', strokeDasharray: '5 4', strokeWidth: 2, inset: 5 }), Plot.ruleY([0])],
}).outerHTML;
const fontPath = new URL('../node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2', import.meta.url).pathname;
const font = fs.readFileSync(fontPath).toString('base64');
const n = summary.notices.toLocaleString('en-US');
const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:'Inter Variable';src:url(data:font/woff2;base64,${font}) format('woff2-variations');font-weight:100 900}
body{margin:0;width:1600px;height:900px;background:#fff;font-family:'Inter Variable',Arial,sans-serif;color:#1f2328;position:relative;overflow:hidden}
.bar{position:absolute;left:0;top:0;width:100%;height:14px;background:#1f5fa8}
h1{position:absolute;left:80px;top:62px;margin:0;font-size:84px;letter-spacing:-0.03em;font-weight:780}
.tag{position:absolute;left:80px;top:170px;font-size:40px;color:#38414b;font-weight:500}
.num{position:absolute;left:80px;top:236px;font-size:30px;color:#5b6470}
.num b{color:#1f2328}
.chart{position:absolute;left:80px;top:300px}
.foot{position:absolute;left:80px;bottom:44px;font-size:26px;color:#5b6470;display:flex;gap:40px}
.foot b{color:#1f5fa8}
</style><div class="bar"></div><h1>${SITE.name}</h1><div class="tag">${SITE.tagline}</div>
<div class="num"><b>${n}</b> DMCA takedown notices published by GitHub, by year (${yearly.at(-1).year} through ${new Date(summary.last+'T00:00:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'})})</div>
<div class="chart">${svg}</div>
<div class="foot"><span>Source: github/dmca, analysis by ${SITE.name}</span><b>${SITE.siteUrl.replace(/^https?:\/\//, '')}</b><span>Not affiliated with GitHub</span></div>`;
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.setContent(html, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: new URL('../public/og.png', import.meta.url).pathname, type: 'png' });
await browser.close();
console.log('wrote public/og.png');
