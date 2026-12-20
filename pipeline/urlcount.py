import json,re,collections
URL=re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9][A-Za-z0-9\-_\.]*)/([A-Za-z0-9\-_\.]+)",re.I)
NET=re.compile(r"entire network of [_\*\[]*([\d,\.]+\s?[kK]?)[_\*\]]* repositories",re.I)
ALLF=re.compile(r"(all (?:of )?(?:its |the |their )?forks|and (?:all )?(?:its |the )?forks|entire (?:fork )?network|all (?:associated|other|known) forks|any (?:and all )?forks|forks? (?:of|network))",re.I)
SKIP_OWNERS={'github','features','about','topics','orgs','settings','login','sponsors','marketplace','collections','pricing','site','contact','security','apps','search','trending','explore','notifications','pulls','issues','codespaces','enterprise'}
def clean_repo(r):
    r=re.sub(r'\.git$','',r); r=r.rstrip('.')
    return r
def urls_in(txt):
    s=set()
    for o,r in URL.findall(txt):
        if o.lower() in SKIP_OWNERS: continue
        r=clean_repo(r)
        if not r: continue
        s.add((o.lower(),r.lower()))
    return s
def split(t):
    # form-style: take section from "What files should be taken down" up to "Have you searched for any forks"
    m=re.search(r"What files should be taken down.*?\*\*(.+?)(?:\*\*Have you searched for any forks|\*\*Is the work licensed|\Z)",t,re.S|re.I)
    return m.group(1) if m else None
def count(t):
    sec=split(t)
    body=t
    # drop GitHub's boilerplate annotation header
    body=body.split('\n---\n',1)[-1] if '\n---\n' in body[:2500] else body
    allu=urls_in(body)
    secu=urls_in(sec) if sec else None
    use=secu if secu is not None else allu
    # if form section exists but has no github urls, fall back to all
    mode='section' if secu else 'all'
    if secu is None or len(secu)==0: use=allu; mode='all'
    net=NET.search(t)
    n=None
    if net:
        g=net.group(1).replace(',','').replace(' ','').lower()
        n=int(float(g[:-1])*1000) if g.endswith('k') else int(float(g))
    nq=re.sub(r'\*\*[^*]{20,}?\*\*','',body,flags=re.S)
    af=bool(ALLF.search(nq))
    return dict(urls=len(use),urls_all=len(allu),mode=mode,net=n,allforks=af,nsec=bool(sec))
if __name__=='__main__':
    recs=json.load(open('recs3.json'))
    for r in recs:
        t=open('repo/'+r['path'],errors='replace').read()
        r.update(count(t))
    json.dump(recs,open('recs4.json','w'))
    N=[r for r in recs if r['kind']=='notice']
    z=sum(1 for r in N if r['urls']==0 and not r['net'])
    print('notices',len(N),'zero urls & no net',z,round(100*z/len(N),1))
    print('with net annotation',sum(1 for r in N if r['net']))
    print('allforks phrase',sum(1 for r in N if r['allforks']), 'allforks & net',sum(1 for r in N if r['allforks'] and r['net']))
    print('form section parsed',sum(1 for r in N if r['nsec']))
    tot=sum(max(r['urls'],r['net'] or 0) for r in N)
    print('sum repos (max(url,net))',tot,'sum urls only',sum(r['urls'] for r in N))
    print('urls dist',collections.Counter(min(r['urls'],6) for r in N))
