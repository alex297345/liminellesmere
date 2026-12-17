import sys, io, struct, json, collections; from srctools.vpk import VPK
from vmapgeo import *; import keyvalues3 as kv3
CS="E:/SteamLibrary/steamapps/common/Counter-Strike Global Offensive/game/csgo/pak01_dir.vpk"
def blocks(d):
    off,n=struct.unpack_from("<II",d,8); p=8+off; o=[]
    for i in range(n):
        t=d[p:p+4].decode(); a,s=struct.unpack_from("<II",d,p+4); o.append((t,d[p+4+a:p+4+a+s])); p+=12
    return o
def find(o,key,out):
    if isinstance(o,dict):
        for k,v in o.items():
            if k==key: out.append(v)
            find(v,key,out)
    elif isinstance(o,(list,tuple)):
        for v in o: find(v,key,out)
    return out
if __name__=="__main__":
    els=load(sys.argv[1]); w=next(e for e in els if e.type=="CMapWorld")
    ms=sorted({n["entity_properties"]["model"] for n,_ in walk(w) if cls(n).startswith("prop_")})
    v=VPK(CS); res={}; err=collections.Counter(); first=True
    for m in ms:
        try: d=v[m+"_c"].read()
        except KeyError: err["not in vpk"]+=1; print("missing",m); continue
        bl=blocks(d)
        if first: print(m,[(t,len(b),b[:4]) for t,b in bl]); first=False
        mn,mx=[],[]
        for t,b in bl:
            if t in("MDAT","DATA"):
                try:
                    k=kv3.read(io.BytesIO(b)).value; find(k,"m_vMinBounds",mn); find(k,"m_vMaxBounds",mx)
                except Exception as e: err[t+" "+type(e).__name__+str(e)[:80]]+=1
        if mn: res[m]=[[min(x[i] for x in mn) for i in range(3)],[max(x[i] for x in mx) for i in range(3)]]
    print(len(ms),"models",len(res),"with bounds",err)
    json.dump(res,open("bounds.json","w")); [print(k,[round(x) for x in a],[round(x) for x in b]) for k,(a,b) in list(res.items())[:25]]
