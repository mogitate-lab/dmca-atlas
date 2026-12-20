#!/usr/bin/env python3
"""Scan dist/ for things that must never be published. Exit 1 on any hit.
Private name lists are read from curation/private/ (git-ignored); without it only the generic checks run."""
import re, sys, json, os, pathlib, urllib.parse, collections
root = pathlib.Path(__file__).resolve().parent.parent
dist = root / 'dist'
text_ext = {'.html', '.js', '.css', '.json', '.xml', '.txt', '.svg', '.md'}
files = [p for p in dist.rglob('*') if p.is_file() and p.suffix in text_ext]
bad = 0
def hit(kind, f, ctx):
    global bad; bad += 1; print(f'LEAK[{kind}] {f.relative_to(root)}: {ctx}')
# 1 e-mail addresses / phone-like / street-address-like
email = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
# 2 phrases that only occur inside notice bodies
phrases = ['good faith belief', 'penalty of perjury', 'Reported Content', 'Rights Holder:', 'authorized to act on behalf', '[private]', '[invalid]',
           'Contact Information', 'Original Work', 'Description of the original', 'Please take down', 'Dear GitHub', 'Sincerely', 'electronic signature', '/s/ ']
# 3 private names
priv = []
pp = root / 'curation' / 'private' / 'grouped_names.json'
if pp.exists():
    for x in json.load(open(pp)):
        for v in (x['key'], x['name']):
            if len(v) >= 4: priv.append(v.lower())
extra = ['wand']  # product shown without a name (see README)
urls = collections.Counter()
for f in files:
    t = f.read_text(errors='ignore'); tl = t.lower()
    for m in email.finditer(t):
        if not m.group(0).endswith(('.png', '.woff2', '.svg')): hit('email', f, m.group(0))
    for ph in phrases:
        if ph.lower() in tl: hit('phrase', f, ph)
    for v in priv + extra:
        if re.search(r'(?<![a-z0-9])' + re.escape(v) + r'(?![a-z0-9])', tl): hit('private-name', f, v)
    for u in re.findall(r'https?://[^\s"\'<>)\]]+', t):
        u = u.rstrip('.,;')
        h = urllib.parse.urlparse(u).netloc
        urls[(h, 'github/dmca/blob' if u.startswith('https://github.com/github/dmca/blob/') else '')] += 1
# 4 private names must also be absent from every file that goes into the public repository
src_files = [p for pat in ('src/**/*', 'pipeline/*.py', 'pipeline/*.sh', 'curation/*.json', 'scripts/*.mjs', 'public/*.svg', 'README.md', 'package.json') for p in root.glob(pat)
             if p.is_file() and p.suffix in text_ext | {'.py', '.sh', '.astro', '.mjs', '.md', '.json'}]
for f in src_files:
    tl = f.read_text(errors='ignore').lower()
    for v in priv + extra:
        if re.search(r'(?<![a-z0-9])' + re.escape(v) + r'(?![a-z0-9])', tl): hit('private-name-in-source', f, v)
print('\nExternal URL hosts found (host, kind): count')
for (h, k), c in sorted(urls.items(), key=lambda x: -x[1]): print(f'  {h} {k}: {c}')
print(f'\nfiles scanned: {len(files)}; private names checked: {len(priv)}; hits: {bad}')
sys.exit(1 if bad else 0)
