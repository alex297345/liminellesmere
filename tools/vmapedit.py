"""Helpers for adding to a CS2 .vmap without touching anything else."""
import copy, random, uuid, math, numpy as np; from dmxrw import *
class Map:
    def __init__(s,path):
        s.D=load(path); s.w=next(e for e in s.D.els if e.type=="CMapWorld"); s.ids={}; s.par={}; s._walk(s.w); s.next=max(s.ids)+1; s.rng=random.Random(1); s.log={}
        s.tprop=next(e for e in s.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="prop_static"); s.tbox=s.ids[4078]
        s.tbent=s.ids.get(1806); s.tdoor_rot=s.ids.get(7851)        # templates: a brush entity (func_buyzone) and the user's own working door
    def _walk(s,n):
        for c in n.get("children") or []: s.ids[c["nodeID"]]=c; s.par[c["nodeID"]]=n; s._walk(c)
    def clone(s,e):
        m={}
        def go(x):
            if id(x) in m: return m[id(x)]
            n=El(x.type,x.name,uuid.UUID(int=s.rng.getrandbits(128)).bytes); m[id(x)]=n
            for k,(t,v) in x.a.items(): n.a[k]=[t,[go(q) if isinstance(q,El) else q for q in v] if t==33 else go(v) if t==1 and isinstance(v,El) else copy.copy(v)]
            return n
        c=go(e); c["nodeID"]=s.next; c["referenceID"]=s.rng.getrandbits(63); c["children"]=[]; s.ids[s.next]=c; s.par[s.next]=s.w; s.next+=1; s.w["children"].append(c); return c
    def count(s,k,n=1): s.log[k]=s.log.get(k,0)+n
    def remove(s,*ids):
        for i in ids: s.par[i]["children"].remove(s.ids[i]); del s.ids[i]; s.count("removed placeholders")
    def prop(s,model,pos,yaw=0,**k):
        e=s.clone(s.tprop); p=e["entity_properties"]; p["model"]="models/shared/%s.vmdl"%model; e["origin"]=tuple(map(float,pos)); e["angles"]=(0.,float(yaw),0.); e["scales"]=(1.,1.,1.); [p.__setitem__(a,str(b)) for a,b in k.items()]
        if model.startswith(("tree_","plant_","bush_","shrub_","groundcover_","hedge_","planter_","chainlink_","hoop_")): p["bakelighting"]="0"       # every leaf would need its own lightmap patch; use light probes instead
        s.count("added "+model); return e
    def brush_entity(s,mesh_ids,classname,**kv):
        """move meshes under a new brush entity (e.g. func_shatterglass); keyvalues as strings"""
        e=s.clone(s.tbent); p=e["entity_properties"]
        for k in list(p.a): del p.a[k]
        for k,v in dict(classname=classname,targetname="",**kv).items(): p.add(k,5,str(v))
        e["origin"]=tuple(map(float,s.verts(s.ids[mesh_ids[0]]).mean(0)))
        for i in mesh_ids: m=s.ids[i]; s.par[i]["children"].remove(m); e["children"].append(m); s.par[i]=e
        s.count("added "+classname); return e
    def door(s,model,pos,yaw,open,name,**kv):
        """swinging door leaf (prop_door_rotating), hinge at pos, leaf along +Y turned by yaw; open: starts open"""
        e=s.clone(s.tdoor_rot); p=e["entity_properties"]
        for k,v in {**dict(model=f"models/shared/{model}.vmdl",targetname=name,spawnpos="1" if open else "0",hardware="1",distance="90",speed="100",spawnflags="8192",opendir="0",ajarangle="0",slavename=""),**kv}.items():
            p[k]=str(v) if k in p else None; k in p.a or p.add(k,5,str(v))
        e["origin"]=tuple(map(float,pos)); e["angles"]=(0.,float(yaw),0.); e["scales"]=(1.,1.,1.); s.count("added doors"); return e
    # ---- meshes ----
    def st(s,m,g,n): return next(x for x in m["meshData"][g]["streams"] if x["semanticName"]==n)
    def verts(s,m):
        p,y,r=(math.radians(a) for a in m["angles"]); cp,sp,cy,sy,cr,sr=math.cos(p),math.sin(p),math.cos(y),math.sin(y),math.cos(r),math.sin(r)
        R=np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]]); return (np.array(s.st(m,"vertexData","position")["data"],float)[m["meshData"]["vertexDataIndices"]]*m["scales"])@R.T+m["origin"]
    def faces(s,m):
        d=m["meshData"]; v=s.verts(m)
        for f,e0 in enumerate(d["faceEdgeIndices"]):
            L=[];e=e0
            while True:
                L.append(e); e=d["edgeNextIndices"][e]
                if e==e0: break
            P=v[[d["edgeVertexIndices"][e] for e in L]]; n=sum(np.cross(P[i]-P[0],P[i+1]-P[0]) for i in range(1,len(P)-1)); yield d["faceDataIndices"][f],[d["edgeVertexDataIndices"][e] for e in L],P,n/(np.linalg.norm(n)+1e-9)
    def paint(s,i,mat,rep,old=None,normal=None,maybe=False):
        """give a mesh (or only faces with material `old` / facing `normal`) a shared texture, repeating every `rep` units"""
        m=s.ids[i]; d=m["meshData"]; path="materials/shared/%s.vmat"%mat; ms=d["materials"]; mi=s.st(m,"faceData","materialindex")["data"]; hit=0
        for fd,cs,P,n in list(s.faces(m)):
            if old and old not in ms[mi[fd]] or normal is not None and np.dot(n,normal)<.95: continue
            if path not in ms: ms.append(path)
            mi[fd]=ms.index(path); a=int(np.argmax(abs(n))); U,V=((0,1,0),(0,0,-1)) if a==0 else ((1,0,0),(0,0,-1)) if a==1 else ((1,0,0),(0,-1,0)); hit+=1
            T=s.st(m,"faceVertexData","texcoord")["data"]
            for c,p in zip(cs,P): T[c]=(float(p@np.array(U)/rep),float(p@np.array(V)/rep))
            s.st(m,"faceData","textureScale")["data"][fd]=(rep/1024,)*2; s.st(m,"faceData","textureAxisU")["data"][fd]=(*map(float,U),0.); s.st(m,"faceData","textureAxisV")["data"][fd]=(*map(float,V),0.)
        s.count("faces retextured",hit); assert hit or maybe,(i,mat)
    def box(s,lo,hi,mat,rep=128):
        """add a plain box of map geometry"""
        assert not 0<min(b-a for a,b in zip(lo,hi))<.25,("too thin for TF2",lo,hi,mat)
        m=s.clone(s.tbox); p=s.st(m,"vertexData","position"); c=[(a+b)/2 for a,b in zip(lo,hi)]; h=[(b-a)/2 for a,b in zip(lo,hi)]
        p["data"]=[tuple(float(h[k]*(1 if v[k]>0 else -1)) for k in range(3)) for v in p["data"]]; m["origin"]=tuple(map(float,c)); m["angles"]=(0.,0.,0.); m["scales"]=(1.,1.,1.); m["meshData"]["materials"]=["materials/shared/%s.vmat"%mat]; mi=s.st(m,"faceData","materialindex"); mi["data"]=[0]*len(mi["data"]); s.paint(m["nodeID"],mat,rep); s.count("added boxes"); return m
    def resize(s,i,lo,hi):
        """move the sides of an existing plain box, keeping its materials and texture alignment"""
        m=s.ids[i]; keep=[]
        for fd,cs,P,n in s.faces(m):
            T=np.array([s.st(m,"faceVertexData","texcoord")["data"][c] for c in cs]); g=np.linalg.lstsq(P-P.mean(0),T-T.mean(0),rcond=1e-6)[0]; keep.append((cs,P.mean(0),T.mean(0),g))
        v=s.verts(m); a,b=v.min(0),v.max(0); assert len(v)==8 and m["angles"]==(0.,0.,0.),i; c=(a+b)/2; p=s.st(m,"vertexData","position"); o=m["origin"]
        for k,vi in enumerate(m["meshData"]["vertexDataIndices"]): p["data"][vi]=tuple(float(((hi if v[k][j]>c[j] else lo)[j]-o[j])/m["scales"][j]) for j in range(3))
        for (fd,cs,P,n),(c2,pm,tm,g) in zip(list(s.faces(m)),keep):
            for q,t in zip(cs,(P-pm)@g+tm): s.st(m,"faceVertexData","texcoord")["data"][q]=tuple(map(float,t))
        s.count("walls trimmed"); return m
    def slide(s,i,axis,old,new):
        """move every corner of a mesh lying at `old` on an axis to `new`, e.g. to trim a roof overhang back to the wall"""
        m=s.ids[i]; v=s.verts(m); hit=abs(v[:,axis]-old)<1.5; assert hit.any(),(i,axis,old); p=s.st(m,"vertexData","position")["data"]; o=np.array(m["origin"],float); sc=np.array(m["scales"],float)
        q,y,r=(math.radians(a) for a in m["angles"]); cp,sp,cy,sy,cr,sr=math.cos(q),math.sin(q),math.cos(y),math.sin(y),math.cos(r),math.sin(r); R=np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
        for k,vi in enumerate(m["meshData"]["vertexDataIndices"]):
            if hit[k]: w=v[k].copy(); w[axis]=new; p[vi]=tuple(map(float,((w-o)@R)/sc))
        assert abs(s.verts(m)[hit][:,axis]-new).max()<.05; s.count("roof edges trimmed")
    def poly(s,verts,faces,mats,rep=128,open_=False):
        """add any closed shape. faces: vertex loops, anticlockwise from outside. mats: one shared texture name per face. open_: allow an open surface (e.g. one flat face)"""
        V=np.array(verts,float); vol=sum(np.dot(V[f[0]],np.cross(V[f[i]],V[f[i+1]])) for f in faces for i in range(1,len(f)-1)); assert open_ or vol>0,"faces wound inside out"          # checked before cloning, so a failed try leaves nothing behind
        o=V.mean(0).round(); m=s.clone(s.tbox); d=m["meshData"]; m["origin"]=tuple(map(float,o)); m["angles"]=(0.,0.,0.); m["scales"]=(1.,1.,1.)
        E={}; end=[]; opp=[]; nx=[]; fc=[]
        for f in faces:
            for a,b in zip(f,f[1:]+f[:1]):
                if (a,b) not in E: k=len(end); E[(a,b)]=k; E[(b,a)]=k+1; end+=[b,a]; opp+=[k+1,k]; nx+=[-1,-1]; fc+=[-1,-1]
        for i,f in enumerate(faces):
            h=[E[(a,b)] for a,b in zip(f,f[1:]+f[:1])]
            for a,b in zip(h,h[1:]+h[:1]): assert nx[a]==-1; nx[a]=b; fc[a]=i
        if open_:                                                  # border half-edges: no face, next = the border half-edge leaving the vertex they end at
            for k in range(len(end)):
                if fc[k]==-1: nx[k]=next(j for j in range(len(end)) if fc[j]==-1 and end[opp[j]]==end[k])
        assert -1 not in nx,"shape is not closed"; n=len(end); u=[]; [u.append(x) for x in mats if x not in u]
        d["vertexEdgeIndices"]=[next(k for (a,b),k in E.items() if a==v) for v in range(len(V))]; d["vertexDataIndices"]=list(range(len(V))); d["edgeVertexIndices"]=end; d["edgeOppositeIndices"]=opp; d["edgeNextIndices"]=nx; d["edgeFaceIndices"]=fc
        d["edgeDataIndices"]=[k//2 for k in range(n)]; d["edgeVertexDataIndices"]=list(range(n)); d["faceEdgeIndices"]=[fc.index(i) for i in range(len(faces))]; d["faceDataIndices"]=list(range(len(faces))); d["materials"]=["materials/shared/%s.vmat"%x for x in u]
        d["vertexData"]["size"]=len(V); d["faceVertexData"]["size"]=n; d["edgeData"]["size"]=n//2; d["faceData"]["size"]=len(faces); d["subdivisionData"]["subdivisionLevels"]=[0]*n; s.st(m,"vertexData","position")["data"]=[tuple(map(float,p-o)) for p in V]
        T,N,G=[],[],[]; FT,FU,FV=[],[],[]; F=[]
        for f in faces:
            q=sum(np.cross(V[f[i]]-V[f[0]],V[f[i+1]]-V[f[0]]) for i in range(1,len(f)-1)); q/=np.linalg.norm(q); a=int(np.argmax(abs(q))); U=np.array([(0,1,0),(1,0,0),(1,0,0)][a],float); U-=q*(U@q); U/=np.linalg.norm(U); W=np.cross(q,U); W*= -1 if (W[2]>0 if a<2 else W[1]>0) else 1; F.append((q,U,W)); FT.append((rep/1024,)*2); FU.append((*map(float,U),0.)); FV.append((*map(float,W),0.))
        for k in range(n): q,U,W=F[fc[k]]; p=V[end[k]]; T.append((float(p@U/rep),float(p@W/rep))); N.append(tuple(map(float,q))); G.append((*map(float,U),-1.))
        for nm,x in(("texcoord",T),("normal",N),("tangent",G)): s.st(m,"faceVertexData",nm)["data"]=x
        for nm,x in(("textureScale",FT),("textureAxisU",FU),("textureAxisV",FV),("materialindex",[u.index(x) for x in mats]),("flags",[0]*len(faces)),("lightmapScaleBias",[0]*len(faces))): s.st(m,"faceData",nm)["data"]=x
        s.st(m,"edgeData","flags")["data"]=[0]*(n//2); s.count("added shapes"); return m
    def sheet(s,corners,mat,rep=128):
        """one flat face (e.g. a shatter-glass pane): corners anticlockwise seen from the side the face looks at"""
        return s.poly(corners,[list(range(len(corners)))],[mat],rep,open_=True)
    def prism(s,profile,y0,y1,mats,caps,rep=128):
        """extrude an (x,z) outline along Y. mats: one per outline edge; caps: texture for both ends"""
        A=sum(profile[i][0]*profile[(i+1)%len(profile)][1]-profile[(i+1)%len(profile)][0]*profile[i][1] for i in range(len(profile)))
        if A<0: k=len(profile); mats=[mats[(k-2-i)%k] for i in range(k)]; profile=profile[::-1]
        k=len(profile); v=[(x,y0,z) for x,z in profile]+[(x,y1,z) for x,z in profile]; return s.poly(v,[list(range(k)),list(range(2*k-1,k-1,-1))]+[[(i+1)%k,i,k+i,k+(i+1)%k] for i in range(k)],[caps,caps]+list(mats),rep)
    def beam(s,a,b,w,h,mat,rep=64):
        """a straight timber or rail from a to b (points on its centre line), w wide, h deep"""
        a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); r=np.cross(d,(0,0,1)) if abs(d[2])<.99 else np.array((1.,0,0)); r/=np.linalg.norm(r); u=np.cross(r,d)
        v=[p+r*x*w/2+u*z*h/2 for p in(a,b) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))]; f=[[0,1,2,3],[7,6,5,4]]+[[(i+1)%4,i,4+i,4+(i+1)%4] for i in range(4)]
        try: return s.poly(v,f,[mat]*6,rep)
        except AssertionError: return s.poly(v,[x[::-1] for x in f],[mat]*6,rep)
    def slab(s,pts,z0,z1,mat,rep=128):
        """flat area from an (x,y) outline, e.g. a path"""
        if sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))<0: pts=pts[::-1]
        k=len(pts); v=[(*p,z0) for p in pts]+[(*p,z1) for p in pts]; return s.poly(v,[list(range(k-1,-1,-1)),list(range(k,2*k))]+[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k)],[mat]*(k+2),rep)
    def move(s,ids,dx,dy):
        for i in ids: x,y,z=s.ids[i]["origin"]; s.ids[i]["origin"]=(x+dx,y+dy,z); s.count("pieces moved")
    def within(s,x0,x1,y0,y1):
        """ids of everything centred inside a rectangle"""
        o=[]
        for i,e in s.ids.items():
            if e.type not in("CMapMesh","CMapEntity","CMapStaticOverlay") or s.par[i].type=="CMapEntity": continue
            p=e["origin"]
            if e.type!="CMapEntity": v=s.verts(e); p=(v.min(0)+v.max(0))/2
            if x0<p[0]<x1 and y0<p[1]<y1: o.append(i)
        return o
    def save(s,path):
        seen=set(); q=[s.D.root]
        while q:
            e=q.pop()
            if id(e) in seen: continue
            seen.add(id(e))
            for t,v in e.a.values(): q+= [x for x in (v if t==33 else [v] if t==1 else []) if isinstance(x,El)]
        s.D.els=[e for e in s.D.els if id(e) in seen]; save(s.D,path)
