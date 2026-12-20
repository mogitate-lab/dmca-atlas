import json,re,collections,difflib
recs=json.load(open('recs4.json'))
N=[r for r in recs if r['kind']=='notice']
# attributor reattribution
import normalize as nz
nz.DIGITSTRIP.update({})
cnt=collections.Counter(re.sub(r'[^a-z0-9]','',r['base'].lower()) for r in recs)
for k in cnt:
    m=re.match(r'^(.*?[a-z])(\d)$',k)
    if m and cnt.get(m.group(1),0)>0: nz.DIGITSTRIP[k]=m.group(1)
for k in ['mojang','minecraft','mojangstudios']: nz.ALIAS.pop(k,None)
nz.ALIAS['microsoftosg']='microsoft'; nz.ALIAS['microsoftwindows']='microsoft'
for k in ('georgia','penguin','kudelskigroup'): pass
def key(b): return nz.key(b)
rh_re=re.compile(r'Rights?\s*Holders?:\s*(.+)')
for r in N:
    r['k']=key(r['base']); r['via_agent']=None
    if r['k']=='attributor':
        t=open('repo/'+r['path'],errors='replace').read()
        hs=[h.strip() for h in rh_re.findall(t)]
        if hs:
            # most common holder
            h=collections.Counter(hs).most_common(1)[0][0]
            r['via_agent']='attributor'; r['holder']=h
            r['k']='AT:'+re.sub(r'[^a-z0-9]','',re.sub(r'\b(inc|llc|ltd|us|uk|australia|india|group|global|\d)\b','',h.lower()))
json.dump(N,open('N_cand.json','w'))
c=collections.Counter(r['k'] for r in N if not r['generic'])
print(len(c),'keys')
top=[k for k,_ in c.most_common(150)]
print([(k,c[k]) for k in top[:150] if k.startswith('AT:')])
# fuzzy tail variants for top 140
tail=[k for k in c if k not in top[:140]]
for k in top[:140]:
    if k.startswith('AT:'): continue
    v=[t for t in tail if len(k)>=4 and (t.startswith(k) or (len(t)>=5 and k.startswith(t)) or difflib.SequenceMatcher(None,k,t).ratio()>=0.88)]
    if v: print(k,c[k],'<-',[(t,c[t]) for t in v][:8])
