import json,re,collections,sys
from urllib.parse import urlparse
sys.path.insert(0,'.')
N=json.load(open('N_cand.json'))
MERGE={'webkulnotice': 'webkul', 'odoo4': 'odoo', 'odoosa': 'odoo', 'odoo13': 'odoo', 'geogiatech': 'georgiatech', 'colbaltstrike': 'cobaltstrike', 'randomhouseuk': 'randomhouse', 'randomhouseaustralia': 'randomhouse', 'droggo': 'droggol', 'droggolthemeprime': 'droggol', 'keyuth': 'keyauth', 'hakerrank': 'hackerrank', 'inpireui': 'inspireui', 'hexray': 'hexrays', 'mcrawhill': 'mcgrawhill', 'mcgrawhillindia': 'mcgrawhill', 'dataincubator': 'thedataincubator', 'taketwolegalaction': 'taketwo', 'openside': 'openinside', 'fonticonsnpm': 'fonticons', 'cengagelearning': 'cengage', 'crunchyrollnpm': 'crunchyroll', 'unisoctechnologies': 'unisoc', 'laligatv': 'laliga', 'yfiless': 'yfiles', 'techmhindra': 'techmahindra', 'bendingspoon': 'bendingspoons', 'geshinimpact': 'genshinimpact', 'bytedancenpm': 'bytedance', 'whmcsltd': 'whmcs', 'whmcsservices': 'whmcs', 'manningpublications': 'manning', 'mantheindustries': 'manthe', 'skyitaliasrl': 'skyitalia', 'hostar': 'hotstar', 'laravelnova': 'laravel'}

# Optional private merge rules (curation/private/private_rules.py, git-ignored). Missing file = those names stay unmerged.
import os
_PRIV = os.environ.get('PRIVATE_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'curation', 'private')
sys.path.insert(0, _PRIV)
try:
    from private_rules import MERGE_PRIVATE
    MERGE.update(MERGE_PRIVATE)
except ImportError:
    print('note: no private merge rules found')

import normalize as nz
def attribute(r):
    k=r['k']
    if k.startswith('AT:'):
        h=r['holder']; kk=nz.key(re.sub(r'[^a-z0-9]+','-',h.lower()).strip('-'))
        k=kk
    return MERGE.get(k,k)
for r in N: r['k2']=attribute(r)
c=collections.Counter(r['k2'] for r in N if not r['generic'])
rank=[k for k,_ in c.most_common()]
json.dump(N,open('N_cand2.json','w'))
print(len(rank),[(k,c[k]) for k in rank[:10]])
# packs for top 150
by=collections.defaultdict(list)
for r in N: by[r['k2']].append(r)
DOM=re.compile(r"https?://(?:www\.)?([a-z0-9\-\.]+\.[a-z]{2,})",re.I)
pack=[]
for i,k in enumerate(rank[:150],1):
    rs=by[k]
    bases=collections.Counter(r['base'] for r in rs)
    ys=sorted((r['y'],r['m'],r['d']) for r in rs)
    doms=collections.Counter()
    snippets=[]
    for r in rs[:60]:
        t=open('repo/'+r['path'],errors='replace').read()
        for d in set(DOM.findall(t)):
            d=d.lower()
            if 'github' in d or d.endswith('lumendatabase.org') or 'wikipedia' in d: continue
            doms[d]+=1
    pack.append(dict(rank=i,key=k,n=c[k],bases=bases.most_common(6),first=ys[0],last=ys[-1],agent=sum(r['agent'] for r in rs),doms=doms.most_common(4),paths=[r['path'] for r in rs[:3]],body_org=collections.Counter(r['body_org'] for r in rs if r['body_org']).most_common(2),via_attr=sum(1 for r in rs if r.get('via_agent'))))
json.dump(pack,open('pack150.json','w'))
