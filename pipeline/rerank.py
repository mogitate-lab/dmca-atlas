import json,re,collections,os,sys
# Optional private rules (curation/private/private_rules.py, git-ignored): hook for names that are never shown.
_PRIV = os.environ.get('PRIVATE_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'curation', 'private')
sys.path.insert(0, _PRIV)
try:
    from private_rules import rerank_hook as PRIVATE_RERANK
except ImportError:
    PRIVATE_RERANK = None
    print('note: no private rerank rules found')
N=json.load(open('N_cand2.json'))
def txt(r): return open('repo/'+r['path'],errors='replace').read()
for r in N:
    k=r['k2']; t=None
    h = PRIVATE_RERANK(r, k, txt) if PRIVATE_RERANK else None
    if h is not None: k = h
    elif k=='magento':
        t=txt(r); k='webkul' if re.search('webkul',t,re.I) else 'magento'
    elif k=='nagravision':
        t=txt(r)
        k='alianza' if 'Alianza' in t else ('discoverycommunications' if 'Discovery' in t else 'nagravision')
    elif k=='yfiles': k='yworks'
    elif k=='minecraft': k='mojang'
    r['k3']=k
json.dump(N,open('N_final.json','w'))
c=collections.Counter(r['k3'] for r in N if not r['generic'])
by=collections.defaultdict(list)
for r in N: by[r['k3']].append(r)
print(c['mojang'],c['discoverycommunications'],c['nagravision'],c['alianza'],c['webkul'],c['magento'])
rank=[k for k,_ in c.most_common(140)]
print([ (i+1,k,c[k]) for i,k in enumerate(rank)])
