"""Stage 8: aggregate -> site/src/data/*.json

Inputs (all inside pipeline/work, git-ignored): N_final.json, recs4.json, repo/ (git metadata only), transparency/
          and ../curation/claimants.public.json (+ optional ../curation/private/grouped_names.json)
Outputs: only counts, dates, names of confirmed organisations and official GitHub file paths.
No notice text, no contact data, no names of unconfirmed individuals/products is written.
"""
import json, csv, sys, os, re, collections, subprocess, statistics
from urllib.parse import quote

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath('..')
OUT = os.path.join(SITE, 'src', 'data'); os.makedirs(OUT, exist_ok=True)
CUR = os.path.join(SITE, 'curation')
MERGE2 = {'burpsuite': 'portswigger'}   # applied after rerank.py (same as the manual review)
BLOB = 'https://github.com/github/dmca/blob/master/'

N = json.load(open('N_final.json'))
RECS = json.load(open('recs4.json'))
for r in N:
    r['k4'] = MERGE2.get(r['k3'], r['k3'])
    r['repos'] = max(r['urls'], r['net'] or 0)
cur = json.load(open(os.path.join(CUR, 'claimants.public.json')))
named = {c['key']: c for c in cur}
priv_path = os.path.join(CUR, 'private', 'grouped_names.json')
grouped = set()
if os.path.exists(priv_path):
    grouped = {x['key'] for x in json.load(open(priv_path))}
else:
    print('WARNING: curation/private/grouped_names.json missing -> individuals/products stay inside "All other claimants".')

def ymd(r): return '%04d-%02d-%02d' % (r['y'], r['m'], r['d'])
YEARS = sorted({r['y'] for r in RECS})
LASTY = YEARS[-1]

# ---- counters / retractions mapped through base -> final key
base2k = collections.defaultdict(collections.Counter)
for r in N:
    if not r['generic']: base2k[r['base']][r['k4']] += 1
other_kind = collections.defaultdict(lambda: collections.Counter())
kind_total = collections.Counter(r['kind'] for r in RECS)
for r in RECS:
    if r['kind'] == 'notice': continue
    c = base2k.get(r['base'])
    if c: other_kind[c.most_common(1)[0][0]][r['kind']] += 1
KIND_CODE = {'notice': 'N', 'counter': 'C', 'retraction': 'R', 'reversal': 'V'}
by = collections.defaultdict(list)
for r in N:
    if not r['generic']: by[r['k4']].append(r)
recs_by_k = collections.defaultdict(list)
for r in RECS:
    if r['kind'] != 'notice':
        c = base2k.get(r['base'])
        if c: recs_by_k[c.most_common(1)[0][0]].append(r)

def url(path): return BLOB + quote(path)

# ---- named claimants
claimants = []; notices = {}
for c in cur:
    k = c['key']; rs = sorted(by[k], key=lambda r: (r['y'], r['m'], r['d']))
    if not rs: print('WARNING: no notices for', k); continue
    yc = collections.Counter(r['y'] for r in rs)
    rows = []
    for r in rs:
        rows.append([ymd(r), 'N', r['repos'] if r['y'] >= 2022 else None, r['net'] if (r['net'] and r['y'] >= 2022) else None, r['path']])
    for r in recs_by_k[k]:
        rows.append([ymd(r), KIND_CODE[r['kind']], None, None, r['path']])
    rows.sort(key=lambda x: x[0], reverse=True)
    notices[c['id']] = rows
    rep22 = [r['repos'] for r in rs if r['y'] >= 2022]
    agent_n = sum(1 for r in rs if r['agent'] or r.get('via_agent'))
    ry = collections.Counter(); 
    for r in rs:
        if r['y'] >= 2022: ry[r['y']] += r['repos']
    pub = {k: v for k, v in c.items() if k not in ('key', 'website', 'evidence_basis', 'confidence', 'rank')}
    claimants.append(dict(pub, ry={str(y): v for y, v in sorted(ry.items())}, n=len(rs), counter=other_kind[k]['counter'], retraction=other_kind[k]['retraction'], reversal=other_kind[k]['reversal'],
        first=ymd(rs[0]), last=ymd(rs[-1]), years={str(y): yc[y] for y in YEARS if yc[y]},
        repos22=sum(rep22), maxrepos22=max(rep22) if rep22 else 0, agent=agent_n > 0 or c['id'] in ('alianza', 'discoverycommunications', 'fontdata', 'bcci')))
claimants.sort(key=lambda c: (-c['n'], c['id']))
for i, c in enumerate(claimants, 1): c['rank'] = i
ids = {c['id'] for c in claimants}
for c in claimants:
    c['children'] = [d['id'] for d in claimants if d.get('parent_id') == c['id']]
    for f in ('parent_id', 'related_id'):
        if c.get(f) and c[f] not in ids: c[f] = None

# ---- fixed groups
def yearcount(rs): 
    cc = collections.Counter(r['y'] for r in rs); return {str(y): cc[y] for y in YEARS if cc[y]}
g_ind = [r for r in N if not r['generic'] and r['k4'] in grouped and r['k4'] not in named]
g_unat = [r for r in N if r['generic']]
g_other = [r for r in N if not r['generic'] and r['k4'] not in grouped and r['k4'] not in named]
groups = dict(
  individuals=dict(name='Individuals and unidentified products', n=len(g_ind), names=len({r['k4'] for r in g_ind}), years=yearcount(g_ind)),
  other=dict(name='All other claimants', n=len(g_other), names=len({r['k4'] for r in g_other}), years=yearcount(g_other)),
  unattributed=dict(name='Not attributable', n=len(g_unat), names=0, years=yearcount(g_unat)))
total_named = sum(c['n'] for c in claimants)

# ---- yearly / monthly
yearly = []
for y in YEARS:
    ns = [r for r in N if r['y'] == y]
    row = dict(year=y, notice=len(ns), counter=sum(1 for r in RECS if r['y'] == y and r['kind'] == 'counter'),
               retraction=sum(1 for r in RECS if r['y'] == y and r['kind'] == 'retraction'), reversal=sum(1 for r in RECS if r['y'] == y and r['kind'] == 'reversal'),
               repos=sum(r['repos'] for r in ns) if y >= 2022 else None)
    yearly.append(row)
monthly = collections.OrderedDict()
for r in sorted(N, key=lambda r: (r['y'], r['m'])):
    k = '%04d-%02d' % (r['y'], r['m']); m = monthly.setdefault(k, [0, 0]); m[0] += 1; m[1] += r['repos']
monthly = {k: [v[0], v[1] if int(k[:4]) >= 2022 else None] for k, v in monthly.items()}

# ---- industries
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace('&', 'and')).strip('-')
ind = collections.OrderedDict()
for c in claimants:
    d = ind.setdefault(c['industry'], dict(name=c['industry'], slug=slug(c['industry']), orgs=[], n=0, years=collections.Counter(), repos22=0))
    d['orgs'].append(c['id']); d['n'] += c['n']; d['repos22'] += c['repos22']
    for y, v in c['years'].items(): d['years'][y] += v
industries = sorted(({**d, 'years': dict(d['years'])} for d in ind.values()), key=lambda d: -d['n'])
for d in industries: d['orgs'].sort(key=lambda i: -next(c['n'] for c in claimants if c['id'] == i))

# ---- events (>= 5000 repositories in one notice)
ev_cfg = json.load(open(os.path.join(CUR, 'events.json')))
allowed = ev_cfg['allowed_names']          # key -> display name for confirmed organisations not in the top 100
events = []
for r in sorted([r for r in N if r['repos'] >= ev_cfg['threshold']], key=lambda r: r['repos'], reverse=True):
    k = r['k4']; nm = named[k]['name'] if k in named else allowed.get(k)
    events.append(dict(date=ymd(r), name=nm, id=(k if k in ids else None), repos=r['repos'], url=(url(r['path']) if nm else None)))
events.sort(key=lambda e: e['date'])
windows = []
for w in ev_cfg['windows']:
    rs = [r for r in N if r['k4'] == w['key'] and ymd(r) >= w['from']]
    windows.append(dict(name=w['name'], id=w['key'], n=len(rs), repos=sum(r['repos'] for r in rs), first=min(ymd(r) for r in rs), last=max(ymd(r) for r in rs)))

# ---- repos per notice distribution (2022 onward)
rp = sorted(r['repos'] for r in N if r['y'] >= 2022 and r['repos'] > 0)
tot22 = sum(rp)
def pct(a, p): return a[min(len(a) - 1, int(p * len(a)))]
big = [x for x in rp if x >= 1000]
dist = dict(notices=len(rp), single=sum(1 for x in rp if x == 1), median=statistics.median(rp), p90=pct(rp, .9), p99=pct(rp, .99),
            ge1000=len(big), ge1000_repos=sum(big), total_repos=tot22, max=rp[-1])
no_count = sum(1 for r in N if r['urls'] == 0 and not r['net'])

# ---- validation vs official CSV (CC BY 4.0, github/transparency)
tp = 'transparency/data/dmca/'
rows = list(csv.DictReader(open(tp + 'dmca_notices_and_projects_taken_down_by_month.csv')))
cs = {(int(r['year']), int(r['month'])): (int(r['Takedown Notices Processed']), int(r['Takedowns'])) for r in rows}
mine = collections.Counter((r['y'], r['m']) for r in N); mrep = collections.Counter()
for r in N: mrep[(r['y'], r['m'])] += r['repos']
months = sorted(cs)
exact = sum(1 for ym in months if mine[ym] == cs[ym][0]); maxdiff = max(abs(mine[ym] - cs[ym][0]) for ym in months)
ratio = sum(mine[ym] for ym in months) / sum(cs[ym][0] for ym in months)
yr_repo = {}
for y in range(2022, 2026):
    a = sum(cs[ym][1] for ym in months if ym[0] == y); b = sum(mrep[ym] for ym in months if ym[0] == y); yr_repo[str(y)] = round(100 * (b - a) / a, 1)
rows2 = list(csv.DictReader(open(tp + 'dmca_takedowns_by_month.csv')))
csv_c = sum(int(r['Retractions, Reversals, and Counter Notices Processed']) for r in rows2)
mine_c = sum(1 for r in RECS if r['kind'] != 'notice' and (r['y'], r['m']) in {(int(x['year']), int(x['month'])) for x in rows2})
validation = dict(months=len(months), first='%04d-%02d' % months[0], last='%04d-%02d' % months[-1], exact=exact, maxdiff=maxdiff, ratio=round(ratio, 5),
                  repo_year_error_pct=yr_repo, csv_other_kinds=csv_c, mine_other_kinds=mine_c, csv_other_from='2021-01')

# ---- summary
def git(path, fmt):
    try: return subprocess.check_output(['git', '-C', path, 'log', '-1', '--format=' + fmt], text=True).strip()
    except Exception: return ''
names_all = len({r['k4'] for r in N if not r['generic']})
singles = sum(1 for k, v in by.items() if len(v) == 1)
ge50 = [k for k, v in by.items() if len(v) >= 50]
named_sorted = [c['n'] for c in claimants]
summary = dict(
  notices=len(N), counter=kind_total['counter'], retraction=kind_total['retraction'], reversal=kind_total['reversal'],
  names=names_all, names_single=singles, ge50_names=len(ge50), ge50_notices=sum(len(by[k]) for k in ge50),
  named_claimants=len(claimants), named_notices=total_named, top10_notices=sum(named_sorted[:10]),
  first=min(ymd(r) for r in N), last=max(ymd(r) for r in N),
  data_commit=git('repo', '%h'), data_commit_date=git('repo', '%cs'),
  transparency_commit=git('transparency', '%h'), transparency_commit_date=git('transparency', '%cs'),
  no_count=no_count, lastyear=LASTY)
summary['groups'] = {k: dict(n=v['n'], names=v['names']) for k, v in groups.items()}
assert summary['named_notices'] + sum(g['n'] for g in groups.values()) == summary['notices'], 'partition mismatch'

def dump(name, obj): json.dump(obj, open(os.path.join(OUT, name), 'w'), ensure_ascii=False, separators=(',', ':'))
dump('summary.json', summary); dump('yearly.json', yearly); dump('monthly.json', monthly); dump('claimants.json', claimants)
dump('notices.json', notices); dump('groups.json', groups); dump('industries.json', industries)
dump('events.json', dict(events=events, windows=windows, threshold=ev_cfg['threshold'])); dump('distribution.json', dict(dist=dist, validation=validation))
print('claimants', len(claimants), 'named notices', total_named, 'groups', {k: v['n'] for k, v in groups.items()}, 'names', names_all)
print('validation', validation); print('dist', dist)
