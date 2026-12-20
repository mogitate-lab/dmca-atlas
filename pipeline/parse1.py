import os,re,collections,json
R='repo'
pat=re.compile(r'^(\d{4})-(\d{2})-(\d{2})-(.+?)(?:\.(md|markdown|MD))?$')
recs=[]
for root,_,fs in os.walk(R):
    if '/.git' in root or root.endswith('.git'): continue
    rel=os.path.relpath(root,R)
    if not re.match(r'^\d{4}',rel): continue
    for f in fs:
        if not f.lower().endswith(('.md','.markdown','. md')) and f!='2014-08-04-Outfit-7-Limited' and f!='2023-08-11-amazon.com': continue
        m=pat.match(f.replace('. md','.md'))
        if not m: print('skip',f); continue
        y,mo,d,s=m.group(1,2,3,4)
        recs.append(dict(path=os.path.join(rel,f),y=int(y),m=int(mo),d=int(d),slug=s))
def kind(s):
    l=s.lower()
    if re.search(r'counter[-_ ]?notice',l): return 'counter'
    if 'retraction' in l or 'retracted' in l or 'withdraw' in l: return 'retraction'
    if 'reversal' in l or 'reversed' in l: return 'reversal'
    return 'notice'
def base(s):
    l=s.lower()
    l=re.sub(r'[-_ ]?(counter[-_ ]?notice|retraction|retracted|reversal|withdrawal|withdrawn)','',l)
    l=re.sub(r'([-_ ]\d+)+$','',l)   # trailing numbering
    l=re.sub(r'[-_ ]+$','',l)
    return l
for r in recs:
    r['kind']=kind(r['slug']); r['base']=base(r['slug'])
json.dump(recs,open('recs.json','w'))
print(len(recs))
print(collections.Counter(r['kind'] for r in recs))
c=collections.Counter(r['base'] for r in recs if r['kind']=='notice')
print('distinct bases',len(c))
for b,n in c.most_common(60): print(n,b)
# singletons
print('singletons',sum(1 for b,n in c.items() if n==1))
