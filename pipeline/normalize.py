import json,re,collections
SUFFIX=['inc','llc','ltd','limited','corp','corporation','co','company','gmbh','media','publishing','publications','education','systems','software','softwares','themes','theme','font','fonts','sa','ag','plc','group','of-america','web-services','enterprise','osg','apps','notice','dmca','takedown','legal','official','team',]
GENERIC=set('source-code code server-code company-code project-code client source-material source-codes sourcecode private-code proprietary-code unity-code game-code code-2 repo repository material content software-code mod-code app-code'.split())
ALIAS={
 'gatech':'georgiatech','georgiatechuniversity':'georgiatech','georgia':'georgiatech','penguin':'randomhouse','penguinrandomhouse':'randomhouse','nagra':'nagravision','nagravision':'nagravision','kudelskigroup':'nagravision','georgiainstituteoftechnology':'georgiatech',
 'hackthebox':'hackthebox','cobalt-strike':'cobaltstrike','colbatstrike':'cobaltstrike','cobaltstrike':'cobaltstrike',
 'randomhouse':'randomhouse','packtpub':'packt','packtpublishing':'packt','openinside':'openinside',
 'fontawesome':'fonticons','mojang':'microsoft','minecraft':'microsoft','mojangstudios':'microsoft',
 'microsoftosg':'microsoft','microsoftwindows':'microsoft','amazoncom':'amazon','amazonwebservices':'amazon','amazoncontentservices':'amazon','amazonpublishing':'amazon',
 'attributor':'attributor','oreillymedia':'oreilly','nintendoofamerica':'nintendo','paytmmall':'paytm','sensetime':'sensetime',
 'epicgames':'epicgames','hexrays':'hexrays','takedomain':'takedomain','take-two':'taketwo','taketwointeractive':'taketwo','2k':'taketwo','rockstargames':'taketwo','rockstar':'taketwo',
 'wileyinc':'wiley','johnwiley':'wiley','pearsoneducation':'pearson','mcgrawhill':'mcgrawhill','mheducation':'mcgrawhill','randomhousellc':'randomhouse',
 'jetbrainss':'jetbrains','guipacks':'guipack','guipack':'guipack','cartoonguipack':'guipack','ultimatecleanguipack':'guipack','cleanminimalistguipack':'guipack',
}
DIGITSTRIP={}
def key(base):
    b=base.lower().replace('.md','')
    toks=[t for t in re.split(r'[-_ .]+',b) if t]
    # strip suffix tokens (only if something remains)
    s='-'.join(toks)
    changed=True
    while changed:
        changed=False
        for suf in sorted(SUFFIX,key=len,reverse=True):
            if s.endswith('-'+suf) and len(s)>len(suf)+3:
                s=s[:-len(suf)-1];changed=True;break
    k=re.sub(r'[^a-z0-9]','',s)
    if k in DIGITSTRIP: k=DIGITSTRIP[k]
    return ALIAS.get(k,ALIAS.get(s,k))
if __name__=='__main__':
    recs=json.load(open('recs2.json'))
    cnt=collections.Counter(re.sub(r'[^a-z0-9]','',r['base'].lower()) for r in recs)
    for k in cnt:
        m=re.match(r'^(.*?[a-z])(\d)$',k)
        if m and cnt.get(m.group(1),0)>0: DIGITSTRIP[k]=m.group(1)
    for r in recs: r['key']=key(r['base']); r['generic']=r['base'] in GENERIC
    json.dump(recs,open('recs3.json','w'))
    N=[r for r in recs if r['kind']=='notice']
    before=len(set(r['base'] for r in N)); after=len(set(r['key'] for r in N if not r['generic']))
    print('notices',len(N),'generic',sum(r['generic'] for r in N),'bases',before,'keys',after)
    c=collections.Counter(r['key'] for r in N if not r['generic'])
    print([ (k,n) for k,n in c.most_common(120)])
