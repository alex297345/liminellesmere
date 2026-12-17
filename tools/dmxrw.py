"""Lossless read/write of Source 2 binary DMX v9 (.vmap). Attributes keep their types, so untouched data is written back unchanged."""
import struct, uuid
FM={2:"i",3:"f",4:"?",7:"i",8:"4B",9:"2f",10:"3f",11:"4f",12:"3f",13:"4f",14:"16f",15:"Q",16:"B"}
class El:
    __slots__=("type","name","guid","a")                       # a: {key: [typeid, value]}
    def __init__(s,type,name="",guid=None): s.type=type; s.name=name; s.guid=guid or uuid.uuid4().bytes; s.a={}
    def __getitem__(s,k): return s.a[k][1]
    def __setitem__(s,k,v): s.a[k][1]=v
    def __contains__(s,k): return k in s.a
    def get(s,k,d=None): return s.a[k][1] if k in s.a else d
    def add(s,k,t,v): s.a[k]=[t,v]
class Doc: pass
def load(path):
    d=open(path,"rb").read(); D=Doc(); p=d.index(b"\n")+1; D.head=d[:p]
    if d[p]==0: p+=1; D.head+=b"\0"
    def i32():
        nonlocal p; v=struct.unpack_from("<i",d,p)[0]; p+=4; return v
    def cs():
        nonlocal p; e=d.index(b"\0",p); s=d[p:e]; p=e+1; return s.decode("utf8","surrogateescape")
    S,E=[],[]
    def sc(t,inl):
        nonlocal p
        if t==1:
            k=i32(); return None if k==-1 else ("ext",cs()) if k==-2 else E[k]
        if t==5: return cs() if inl else S[i32()]
        if t==6: n=i32(); v=d[p:p+n]; p+=n; return v
        f="<"+FM[t]; v=struct.unpack_from(f,d,p); p+=struct.calcsize(f); return v[0] if len(v)==1 else v
    def val(t,inl): return [sc(t-32,True) for _ in range(i32())] if t>32 else sc(t,inl)
    def attrs(inl):
        nonlocal p; o=[]
        for _ in range(i32()):
            k=cs() if inl else S[i32()]; t=d[p]; p+=1; o.append((k,t,val(t,inl)))
        return o
    D.prefix=[attrs(True) for _ in range(i32())]; S+=[cs() for _ in range(i32())]; D.strings=list(S); n=i32()
    for _ in range(n): t,nm=S[i32()],S[i32()]; g=d[p:p+16]; p+=16; E.append(El(t,nm,g))
    for e in E:
        for k,t,v in attrs(False): e.a[k]=[t,v]
    assert p==len(d),(p,len(d)); D.els=E; D.root=E[0]; return D
def save(D,path):
    E=[]; seen={}                                              # keep original order, append new elements found by walking
    for e in D.els: seen[id(e)]=len(E); E.append(e)
    i=0
    while i<len(E):
        for t,v in E[i].a.values():
            for x in (v if t==33 else [v] if t==1 else []):
                if isinstance(x,El) and id(x) not in seen: seen[id(x)]=len(E); E.append(x)
        i+=1
    S=list(D.strings); ix={}
    for k,s in enumerate(S): ix.setdefault(s,k)
    def si(s):
        if s not in ix: ix[s]=len(S); S.append(s)
        return ix[s]
    z=lambda s:s.encode("utf8","surrogateescape")+b"\0"; I=struct.Struct("<i").pack
    def sc(t,v,inl):
        if t==1: return I(-1) if v is None else I(-2)+z(v[1]) if isinstance(v,tuple) else I(seen[id(v)])
        if t==5: return z(v) if inl else I(si(v))
        if t==6: return I(len(v))+v
        return struct.pack("<"+FM[t],*(v if isinstance(v,(tuple,list)) else (v,)))
    val=lambda t,v,inl:I(len(v))+b"".join(sc(t-32,x,True) for x in v) if t>32 else sc(t,v,inl)
    hd=b"".join(I(si(e.type))+I(si(e.name))+e.guid for e in E)
    body=b"".join(I(len(e.a))+b"".join(I(si(k))+bytes([t])+val(t,v,False) for k,(t,v) in e.a.items()) for e in E)
    pre=I(len(D.prefix))+b"".join(I(len(a))+b"".join(z(k)+bytes([t])+val(t,v,True) for k,t,v in a) for a in D.prefix)
    open(path,"wb").write(D.head+pre+I(len(S))+b"".join(map(z,S))+I(len(E))+hd+body)
