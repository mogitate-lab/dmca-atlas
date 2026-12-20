import json,re,os,collections
recs=json.load(open('recs.json'))
ORG=r"((?:[A-Z][\w&'’\.\-]*\s?){1,5}?(?:Co\.,?\s?Ltd\.?|Inc\.?|LLC|L\.L\.C\.|Ltd\.?|Limited|GmbH|Corporation|Corp\.?|S\.A\.?|SAS|B\.V\.|AG|LLP|PLC|Pvt\.?\s?Ltd\.?|Pte\.?\s?Ltd\.?|Company|AB|KK|K\.K\.|Group|Entertainment|Games|Studios?|Publishing|Education|Software|Technologies|Technology))"
KW=re.compile(r"(?:on behalf of|authorized (?:by|agent (?:of|for))|authorised (?:by|to act for)|(?:legal )?(?:representative|counsel|agent|attorney|employee|owner|employed) (?:of|for|at|by)|our (?:client|customer)s?,?|works? for|behalf of the copyright owner,?|copyright (?:holder|owner)s? (?:is|are|of)|(?:an? )?(?:owner|member|officer|director|manager|employee|engineer|developer|counsel|lawyer|representative) (?:of|at|for)|,\s*the owner of|a subsidiary of|owned by|belongs to|property of)\s*:?\s*(?:the\s+)?(?:company\s+)?"+ORG)
AGENT=re.compile(r"(anti-?piracy|law (?:firm|office)|attorneys? at law|\bLLP\b|\bP\.C\.|on behalf of our (?:client|customer)|our (?:client|customer)|MarkMonitor|Corsearch|BrandShield|Irdeto|Ventegus|Remove Your Media|RemoveYourMedia|Vobile|Pirate Eye|Muso|Digital Content Protection|Rightsholder Services|DMCA (?:agent|service)|authorized (?:agent|representative) of|IP protection|enforcement agency|Attributor|Entura|Hogan Lovells|Latham|Wiggin|Cozen|Kirkland|Covington|Baker McKenzie|Greenberg)",re.I)
def sect(t):
    m=re.search(r"nature of your copyright ownership or authorization[^\n]*\*\*\s*(.+?)(?:\n\s*\*\*|\Z)",t,re.S)
    return m.group(1).strip() if m else None
def body_org(t):
    s=sect(t)
    for txt in ([s] if s else [])+[t[:2500]]:
        if not txt: continue
        m=KW.search(txt)
        if m: return m.group(1).strip(' ,.'),('sect' if txt is s else 'head')
    return None,None
if __name__=='__main__':
    out=[]
    for r in recs:
        t=open('repo/'+r['path'],errors='replace').read()
        org,src=body_org(t)
        r['body_org']=org;r['body_src']=src
        r['agent']=bool(AGENT.search(t[:4000]))
        out.append(r)
    json.dump(out,open('recs2.json','w'))
    n=len(out)
    print('body_org found',sum(1 for r in out if r['body_org']),n)
    print('agent hint',sum(1 for r in out if r['agent']))
    c=collections.Counter(r['body_org'] for r in out if r['body_org'])
    print(c.most_common(40))
