// After `astro build`: write dist/_headers (Cloudflare Pages), enforce release checks, report size and file count.
import fs from 'node:fs';
import path from 'node:path';
import { SITE } from '../src/config.mjs';

const dist = new URL('../dist/', import.meta.url).pathname;
const gc = SITE.goatcounterCode;
const release = process.env.RELEASE === '1';

if (release) {
  const problems = [];
  if (SITE.repoIsPlaceholder) problems.push('repoUrl is still the placeholder (src/config.mjs or REPO_URL)');
  if (!gc) problems.push('goatcounterCode is empty (GOATCOUNTER_CODE)');
  if (/localhost|127\.0\.0\.1/.test(SITE.siteUrl)) problems.push('siteUrl points to localhost');
  if (problems.length) { console.error('RELEASE CHECK FAILED:\n - ' + problems.join('\n - ')); process.exit(1); }
}

const gcScript = gc ? ' https://gc.zgo.at' : '';
const gcConnect = gc ? ` https://${gc}.goatcounter.com` : '';
const csp = [
  "default-src 'self'",
  `script-src 'self'${gcScript}`,
  "style-src 'self' 'unsafe-inline'", // Observable Plot writes style attributes and <style> into its SVG
  `img-src 'self' data: blob:${gcConnect}`,
  "font-src 'self'",
  `connect-src 'self'${gcConnect}`,
  "base-uri 'self'", "form-action 'self'", "frame-ancestors 'none'", "object-src 'none'",
].join('; ');
fs.writeFileSync(path.join(dist, '_headers'), `/*
  Content-Security-Policy: ${csp}
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Cache-Control: public, max-age=0, must-revalidate

/_astro/*
  Cache-Control: public, max-age=31536000, immutable

/og.png
  Cache-Control: public, max-age=86400

/favicon.svg
  Cache-Control: public, max-age=86400
`);

fs.writeFileSync(path.join(dist, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${new URL('/sitemap-index.xml', SITE.siteUrl).href}\n`);

let files = 0, bytes = 0, max = { size: 0, f: '' };
(function walk(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) walk(p); else { const s = fs.statSync(p).size; files++; bytes += s; if (s > max.size) max = { size: s, f: path.relative(dist, p) }; } } })(dist);
const mib = (b) => (b / 1048576).toFixed(2) + ' MiB';
console.log(`[postbuild] files: ${files} (limit 20,000), total: ${mib(bytes)}, largest: ${max.f} ${mib(max.size)} (limit 25 MiB)`);
if (files > 20000 || max.size > 25 * 1048576) { console.error('Exceeds Cloudflare Pages free limits'); process.exit(1); }
