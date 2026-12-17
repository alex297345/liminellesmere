import sys; from vmapgeo import *
els=load(sys.argv[1]); w=next(e for e in els if e.type=="CMapWorld")
c=collections.Counter(); sc=collections.defaultdict(list); sol=collections.Counter()
for n,ps in walk(w):
    k=cls(n)
    if k.startswith("prop_"):
        m=n["entity_properties"]["model"]; c[m]+=1; sc[m].append(tuple(round(x,2) for x in n["scales"])); sol[n["entity_properties"].get("solid")]+=1
    elif k and not k.startswith("light_rect"): print(k,[round(x) for x in n["origin"]],[round(x) for x in n["angles"]],{a:b for a,b in n["entity_properties"].items() if a in("message","color","brightness","targetname","enabled","bomb_site_designation","team","priority","skyname") and b!=""})
print(sol); 
for m,k in c.most_common(110): print(k,m.replace("models/",""),collections.Counter(sc[m]).most_common(2))
r=[n for n,_ in walk(w) if cls(n)=="light_rect"]; print(dict(r[0]["entity_properties"]))
