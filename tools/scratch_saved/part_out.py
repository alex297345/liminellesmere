import bpy, math, random
from mathutils import Vector as V, Matrix
R="C:/Users/alex2/tf2-mapping/shared/"
mats={}
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system="NONE"; mats.clear(); random.seed(5)
def mat(n):
    if n not in mats:
        m=bpy.data.materials.new(n); m.use_nodes=True; i=m.node_tree.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(R+f"textures/{n}/color.png"); m.node_tree.links.new(i.outputs[0],m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); mats[n]=m
    return mats[n]
def mesh(name,vs,fs,m=None,uvs=None,rep=64,along=None):
    """uvs: per-face-corner; otherwise box mapped at `rep` units per repeat, with the texture's V along the axis `along`"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(mat(m)); L=me.uv_layers.new(name="UV").data; s=random.random()
        for p in me.polygons:
            a=max(range(3),key=lambda k:abs(p.normal[k])); ax=[k for k in range(3) if k!=a]
            if along is not None and along in ax: ax=[[k for k in ax if k!=along][0],along]
            for j,l in enumerate(p.loop_indices):
                c=me.vertices[me.loops[l].vertex_index].co; L[l].uv=uvs[p.index][j] if uvs else (c[ax[0]]/rep+s,c[ax[1]]/rep+s*.7)
    return o
def box(n,c,s,m=None,rot=(0,0,0),along=None,bev=0,rep=64):
    x,y,z=(q/2 for q in s); vs=[V((i*x,j*y,k*z)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(n,vs,fs,m,along=along,rep=rep); M=Matrix.Translation(c)@(Matrix.Rotation(math.radians(rot[2]),4,"Z")@Matrix.Rotation(math.radians(rot[1]),4,"Y")@Matrix.Rotation(math.radians(rot[0]),4,"X")); o.data.transform(M)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=1
    return o
def beam(n,a,b,w,m,sides=6):
    a,b=V(a),V(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); vs=[p+(u*math.cos(t)+v*math.sin(t))*w/2 for p in(a,b) for t in(2*math.pi*k/sides for k in range(sides))]
    return mesh(n,vs,[(k,(k+1)%sides,sides+(k+1)%sides,sides+k) for k in range(sides)]+[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))],m)
SCALE=1.3
def done(n,k=1):
    for o in bpy.data.objects:
        if k!=1: o.data.transform(Matrix.Scale(k,4))
    bpy.ops.wm.save_as_mainfile(filepath=R+f"props/{n}.blend"); print("made",n)
SPRIG={"leaf_big":"sprig_big","leaf_tree":"sprig_tree","leaf_maroon":"sprig_maroon","leaf_yellow":"sprig_yellow","leaf_fern":"sprig_fern","leaf_hedge":"sprig_hedge","leaf_dark":"sprig_dark"}
def sprigs(n,vs,tex,out,keep=.5,big=2.1):
    """leafy twig cards in place of single leaves. vs: 4 corners per leaf (base, side, tip, side); out: per leaf the direction that counts as "outwards", so the whole plant is shaded as one rounded shape"""
    if tex not in SPRIG: return None
    rs=random.getstate(); P,F,U,N=[],[],[],[]
    for k in range(0,len(vs),4):
        if random.random()>keep: continue
        b,s1,tp,s2=vs[k:k+4]; c=(b+tp)/2; t=tp-b; h=t.length*big/2; t=t.normalized(); w=(s1-s2).normalized(); o=out[k//4]; i=len(P); q=random.randrange(4); u0,v0=q%2*.5,q//2*.5; fl=random.choice((0,1))
        P+=[c-t*h-w*h,c-t*h+w*h,c+t*h+w*h,c+t*h-w*h]; a,b_=u0+.02,u0+.48; a,b_=(b_,a) if fl else (a,b_); T=[(a,v0+.06),(b_,v0+.06),(b_,v0+.49),(a,v0+.49)]; F+=[(i,i+1,i+2,i+3),(i+3,i+2,i+1,i)]; U+=[T,T[::-1]]
        m=[(o+(x-c)/(h*3.2)).normalized() for x in P[i:i+4]]; N+=m+m[::-1]
    random.setstate(rs); ob=mesh(n,P,F,SPRIG[tex],U); me=ob.data
    for f in me.polygons: f.use_smooth=True
    me.normals_split_custom_set([tuple(x) for x in N]); return ob
def leafy(n,vs,fs,uv,tex,out,**k): return sprigs(n,vs,tex,out,**k) or mesh(n,vs,fs,tex,uv)
def bay(n,kind,flip,w=163):
    start(); s=-1 if flip else 1; box("plinth",(1.2,0,15),(2.4,w,30),"painted_red")
    for y in(-54,0,54): box(f"vent{y}",(2.45,y,20),(.2,34,2.4),"asphalt")
    box("drip",(2.2,0,31),(4.4,w,1.6),"white_paint")
    if kind=="window":
        box("panel",(.9,0,57),(1.8,w,51),"cream_panel"); box("joint",(1.9,s*12,57),(.3,.8,51),"white_paint"); frames=[(84,132),(139,163)]
    else: box("panel",(1,0,84),(2,w,105),"cream_panel" if kind=="plain" else "cream_ribbed",rep=64); frames=[(139,163)]
    for i,(z0,z1) in enumerate(frames):
        d=s*(8 if i==0 else -4)
        for y0,y1 in((-w/2,d),(d,w/2)):
            f=3.2; box("ft",(2.4,(y0+y1)/2,z1-f/2),(4.8,y1-y0,f),"white_paint"); box("fb",(2.4,(y0+y1)/2,z0+f/2),(4.8,y1-y0,f),"white_paint")
            for y in(y0+f/2,y1-f/2): box("fs",(2.4,y,(z0+z1)/2),(4.8,f,z1-z0-2*f),"white_paint")
            a0,a1,b0,b1=y0+f,y1-f,z0+f,z1-f; cur=(1 if (y0<0)==(s>0) else 0); U=(0,1) if cur else (1.35,.65) ; vr=(0,1) if i==0 else (.62,1); U=U if i==0 else (.45,.98)
            mesh("glass",[(1.6,a0,b0),(1.6,a1,b0),(1.6,a1,b1),(1.6,a0,b1)],[(0,1,2,3)],"window_glass",[[(U[0],vr[0]),(U[1],vr[0]),(U[1],vr[1]),(U[0],vr[1])]])
    box("sill",(3.4,0,83),(6.8,w,2),"white_paint") if kind=="window" else None
    box("head",(2,0,135.5),(4,w,7),"white_paint"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("col_wall",(2.4,0,88),(4.8,w,176)); done(n)
def blades(n,count,L,w,lean,m,spread=3):
    vs,fs,uv=[],[],[]
    for i in range(count):
        a=random.uniform(0,2*math.pi); l=L*random.uniform(.65,1); ln=lean*random.uniform(.35,1.1); d=V((math.cos(a),math.sin(a),0)); t=V((-d.y,d.x,0)); b=d*random.uniform(0,spread); k0=len(vs)
        for k in range(5): q=k/4; p=b+d*(l*math.sin(ln)*q**1.5)+V((0,0,l*(q*math.cos(ln*.55)-.32*ln*q**3))); hw=w/2*(1-q**2.2)+.05; vs+=[p-t*hw,p+t*hw]
        for k in range(4): j=k0+2*k; f=(j,j+1,j+3,j+2); u=random.random(); c=[(u,k/4),(u+.12,k/4),(u+.12,(k+1)/4),(u,(k+1)/4)]; fs+=[f,f[::-1]]; uv+=[c,c[::-1]]
    o=mesh(n,vs,fs,m,uv); return o
def pane(y0,y1,z0,z1,x,tex,flip=False,u=(0,1),v=(0,1)):
    vs=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; uv=[(u[0],v[0]),(u[1],v[0]),(u[1],v[1]),(u[0],v[1])]
    mesh("glass",vs[::-1] if flip else vs,[(0,1,2,3)],tex,[uv[::-1] if flip else uv])
def ribbon(n,w,h,groups,per,depth=8,both=True):
    """long window: `groups` big lights, each split into `per` panes; origin bottom centre, faces +X"""
    start(); box("bot",(0,0,2),(depth+3,w,4),"white_paint"); box("top",(0,0,h-2),(depth,w,4),"white_paint"); gw=w/groups
    for g in range(groups+1): y=-w/2+g*gw; y=min(max(y,-w/2+2.5),w/2-2.5); box("mull",(0,y,h/2),(depth,5,h-8),"white_paint")
    for g in range(groups):
        y0=-w/2+g*gw; pw=gw/per
        for k in range(1,per): box("bar",(0,y0+k*pw,h/2),(depth-3,1.8,h-8),"white_paint")
        pane(y0,y0+gw,4,h-4,1,"window_blue",u=(g*.37,g*.37+gw/110))
        if both: pane(y0,y0+gw,4,h-4,-1,"window_blue",True,u=(g*.37,g*.37+gw/110))
    box("col",(0,0,h/2),(depth,w,h)); done(n)
def screen(n,w,h):
    start(); box("b",(0,0,2),(3.4,w,4),"white_paint"); box("t",(0,0,h-2),(3.4,w,4),"white_paint"); box("m",(0,0,h*.36),(3.2,w,3),"white_paint"); k=max(2,round(w/26))
    for i in range(k+1): y=-w/2+1.5+(w-3)*i/k; box("v",(0,y,h/2),(3.4,3,h-8),"white_paint")
    pane(-w/2,w/2,4,h-4,.4,"glass_pale",u=(0,w/128)); pane(-w/2,w/2,4,h-4,-.4,"glass_pale",True,u=(0,w/128)); box("col",(0,0,h/2),(3.4,w,h)); done(n)
def doors(n,w,h,side,hd=94):
    """white double doors standing open, with glazed sidelights and top light; origin floor centre, faces +X"""
    start(); o=w/2-side
    for s in(-1,1):
        box("jamb",(0,s*(w/2-1.5),h/2),(5,3,h),"white_paint"); box("post",(0,s*(o+1.5),h/2),(5,3,h),"white_paint") if side>3 else None
        if side>3: a,b=sorted((s*(o+3),s*(w/2-3))); pane(a,b,30,h-3,.4,"glass_pale",u=(0,.2)); pane(a,b,30,h-3,-.4,"glass_pale",True,u=(0,.2)); box("kick",(0,(a+b)/2,15),(2.5,b-a,30),"white_paint"); box("col_side",(0,(a+b)/2,h/2),(4,abs(b-a)+6,h))
        lw=o-1; x=lw/2+3; y=s*(o-1.2)       # leaf folded outwards, against the side
        box("l0",(x,y,5),(lw,2,10),"white_paint"); box("l1",(x,y,hd-4),(lw,2,6),"white_paint"); box("l2",(x,y,38),(lw,2,6),"white_paint")
        for e in(-1,1): box("lv",(x+e*(lw/2-2),y,hd/2),(4,2,hd-4),"white_paint")
        for t in(-.3,.3):
            q=mesh("g",[(3,y+t,10),(3+lw,y+t,10),(3+lw,y+t,hd-7),(3,y+t,hd-7)],[(0,1,2,3) if t<0 else (3,2,1,0)],"glass_pale",[[(0,0),(.4,0),(.4,.8),(0,.8)]])
        box("handle",(3+lw-5,y-s*2,46),(1.2,2.6,10),"dark_metal"); box("col_leaf%d"%s,(x,y,hd/2),(lw,2.4,hd))
    box("head",(0,0,h-1.5),(5,w,3),"white_paint"); box("trans",(0,0,hd+1),(5,w,3),"white_paint"); pane(-w/2,w/2,hd+2,h-3,.4,"glass_pale",u=(0,.9),v=(0,.15)); pane(-w/2,w/2,hd+2,h-3,-.4,"glass_pale",True,u=(0,.9),v=(0,.15)); box("col_top",(0,0,(h+hd)/2),(5,w,h-hd)); done(n)
def ring(r,z,n=20): return [V((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)) for k in range(n)]
def leafcloud(n,blobs,count,L,Wd,tex,flat=.5):
    """leaf cards scattered on the shells of ellipsoid blobs [(centre, radii)]"""
    from mathutils import noise; mid=sum((V(b[0]) for b in blobs),V((0,0,0)))/len(blobs)
    vs,fs,uv,out=[],[],[],[]; tot=sum(b[1][0]*b[1][1]+b[1][0]*b[1][2] for b in blobs)
    for c,rd in blobs:
        for _ in range(int(count*(rd[0]*rd[1]+rd[0]*rd[2])/tot)):
            q=V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); k=random.uniform(.66,1.03)*(1+(.3 if max(rd)>45 else .12)*noise.noise(q*2.1+V(c)*.013)); p=V(c)+V((q.x*rd[0],q.y*rd[1],q.z*rd[2]))*k
            if any(sum(((p[j]-V(c2)[j])/r2[j])**2 for j in range(3))<.45 for c2,r2 in blobs if c2!=c): continue
            t=(q.orthogonal().normalized()*random.uniform(-1,1)+q.cross(q.orthogonal()).normalized()*random.uniform(-1,1)-V((0,0,.5))).normalized(); s=(q*flat+t.cross(q)).cross(t).normalized(); s=t.cross(q+V((random.gauss(0,.35),random.gauss(0,.35),random.gauss(0,.35)))).normalized(); l,w=L*random.uniform(.75,1.25),Wd*random.uniform(.75,1.25); i=len(vs); vs+=[p-t*l/2,p+s*w/2,p+t*l/2,p-s*w/2]; h=random.random(); u=[(h,0),(h+.14,.5),(h+.07,1),(h-.07,.5)]; fs+=[(i,i+1,i+2,i+3),(i+3,i+2,i+1,i)]; uv+=[u,u[::-1]]; g=p-mid; out.append((q*.7+(g.normalized() if g.length>1 else q)*.45+V((0,0,.2))+V([random.gauss(0,.1) for _ in range(3)])).normalized())
    return leafy(n,vs,fs,uv,tex,out)
def fence(n,w,h,gate=False,fr="paint_darkgreen"):
    start(); [beam("post",(0,y,0),(0,y,h+3),3.4,fr,8) for y in((-w/2+1.7,) if not gate else (-w/2+1.7,w/2-1.7))]; beam("rail",(0,-w/2,h),(0,w/2,h),2.6,fr,6); z0=0 if not gate else 108
    if gate: beam("head",(0,-w/2,108),(0,w/2,108),2.6,fr,6)
    q=mesh("link",[(0,-w/2,z0+1),(0,w/2,z0+1),(0,w/2,h),(0,-w/2,h)],[(0,1,2,3)],"chainlink",[[(0,z0/48),(w/48,z0/48),(w/48,h/48),(0,h/48)]]); q=mesh("link2",[(-.2,-w/2,z0+1),(-.2,w/2,z0+1),(-.2,w/2,h),(-.2,-w/2,h)],[(3,2,1,0)],"chainlink",[[(0,h/48),(w/48,h/48),(w/48,z0/48),(0,z0/48)]])
    if not gate: box("col",(0,0,h/2),(3,w,h))
    else: box("col_top",(0,0,(h+108)/2),(3,w,h-108))
    done(n)
def bay_open(n,w):
    """wall section around a real opening (z 68-124): plinth, panel, window frame, small top windows"""
    start(); box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("panel",(.9,0,49),(1.8,w,38),"cream_panel"); box("mid",(.9,0,131),(1.8,w,14),"cream_panel"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("sill",(3.4,0,67),(6.8,w,2.4),"white_paint"); box("head",(2.4,0,125.5),(4.8,w,3),"white_paint")
    for y in(-w/2+1.6,0,w/2-1.6): box("bar",(2.4,y,96),(4.8,3.2,56),"white_paint")
    for y0,y1 in((-w/2,-4),(-4,w/2)):
        for z in(140,161): box("f",(2.4,(y0+y1)/2,z),(4.8,y1-y0,3),"white_paint")
        for y in(y0+1.6,y1-1.6): box("f",(2.4,y,150.5),(4.8,3.2,20),"white_paint")
        pane(y0+3,y1-3,141,160,1.6,"window_glass",u=(.45,.98),v=(.62,1))
    box("col_low",(2.4,0,34),(4.8,w,68)); box("col_top",(2.4,0,150),(4.8,w,52)); done(n)
def shell(panel_z=137,w=151):
    """plinth, plain panel and three small top windows shared by the sections below; faces +X"""
    start(); box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("panel",(.5,0,(31+panel_z)/2),(1,w,panel_z-31),"cream_panel"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("head",(2,0,135.5),(4,w,7),"white_paint")
    for z in(140.5,161.5): box("f",(2.4,0,z),(4.8,w,3),"white_paint")
    for y in(-73.8,-23,27,73.8): box("f",(2.4,y,151),(4.8,3.2,18),"white_paint")
    for a_,b_ in((-72.2,-24.6),(-21.4,25.4),(28.6,72.2)): pane(a_,b_,142,160,1.6,"window_glass",u=(.45,.98),v=(.62,1))
    box("col",(2.4,0,88),(4.8,w,176))
def light(y0,y1,z0,z1,tex="window_glass",u=(.45,.98),v=(0,1),f=3.2,x=2.2):
    """framed pane"""
    for z in(z0+f/2,z1-f/2): box("lf",(2.6,(y0+y1)/2,z),(4.6,y1-y0,f),"white_paint")
    for y in(y0+f/2,y1-f/2): box("lf",(2.6,y,(z0+z1)/2),(4.6,f,z1-z0-2*f),"white_paint")
    pane(y0+f,y1-f,z0+f,z1-f,x,tex,u=u,v=v)
def clipped(n,L_,D_,H_,cnt,tex,seed,big=1,rough=5,extra=None):
    """dense hedge block: L along Y, D along X"""
    start(); random.seed(seed)
    for tx,ct,bg in((tex,cnt,big),)+((extra,) if extra else ()):
        vs,fs,uv=[],[],[]
        for _ in range(ct):
            f=random.choices((0,1,2),(L_*D_,2*L_*H_,2*D_*H_))[0]; s=random.choice((-1,1)); j=random.uniform(-rough,rough*.6)
            if f==0: p,q=V((random.uniform(-D_/2,D_/2),random.uniform(-L_/2,L_/2),H_+j)),V((0,0,1))
            elif f==1: p,q=V((s*(D_/2+j),random.uniform(-L_/2,L_/2),random.uniform(2,H_))),V((s,0,0))
            else: p,q=V((random.uniform(-D_/2,D_/2),s*(L_/2+j*.5),random.uniform(2,H_))),V((0,s,0))
            q=(q+V((random.gauss(0,.5),random.gauss(0,.5),random.gauss(.25,.5)))).normalized(); t=(V((0,0,1))-q*q.z+V((random.gauss(0,.5),random.gauss(0,.5),0))).normalized(); w=t.cross(q).normalized(); l,b=random.uniform(6,10)*bg,random.uniform(3,4.8)*bg; k=len(vs); vs+=[p-t*l/2,p+w*b/2,p+t*l/2,p-w*b/2]; h=random.random(); c=[(h,0),(h+.1,.5),(h+.05,1),(h-.05,.5)]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+1,k)]; uv+=[c,c[::-1]]
        leafy("leaves",vs,fs,uv,tx,[((lambda c:V((max(-1,min(1,c.x/(D_/2)))**3,max(-1,min(1,c.y/(L_/2)))**5,max(-.2,min(1,c.z/H_))**3+.12)))((vs[k]+vs[k+2])/2)).normalized() for k in range(0,len(vs),4)])
    box("core",(0,0,H_/2-3),(D_-11,L_-9,H_-9),"leaf_maroon" if tex=="leaf_maroon" else "leaf_dark"); box("col",(0,0,H_/2),(D_,L_,H_)); done(n)
from mathutils import noise as _n
def steel(n,pts,h=40):
    start(); Z=[(x,y,z) for x,y,z in pts]; a,b=V(Z[0]),V(Z[1]); L=(b-a).length; k_=max(1,round(L/62))
    for i in range(k_+1): q=a.lerp(b,i/k_); beam("post",q,q+V((0,0,h)),2.2,"galvanised",6)
    for q in(h,h*.52): beam("bar",a+V((0,0,q)),b+V((0,0,q)),2.2,"galvanised",6)
    c=(a+b)/2+V((0,0,h/2)); s=(abs(b.x-a.x)+2.5,abs(b.y-a.y)+2.5,h)
    if abs(a.z-b.z)<1: box("col",c,s)
    done(n)
def open_bay(n,kind,flip=0,w=151):
    """wall section whose windows are real holes: outside skin at x 0..5, varnished timber inside at x -6..-9; the wall itself is map geometry"""
    start(); s=-1 if flip else 1; box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("head",(2,0,135.5),(4,w,7),"white_paint"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("in_head",(-7,0,135.5),(2,w,9),"wood_orange",along=1); box("in_top",(-6.8,0,168),(1.6,w,10),"wood_orange",along=1)
    def frame(y0,y1,z0,z1,f=3.2):
        for x_,d_,m_ in((2.4,4.8,"white_paint"),(-6.9,1.8,"wood_orange")):
            for z in(z0+f/2,z1-f/2): box("f",(x_,(y0+y1)/2,z),(d_,y1-y0,f),m_)
            for y in(y0+f/2,y1-f/2): box("f",(x_,y,(z0+z1)/2),(d_,f,z1-z0-2*f),m_)
    q=-4*s
    for a_,b_ in((-w/2,q),(q,w/2)): frame(a_,b_,139,163)
    if kind=="win":
        box("panel",(.9,0,57),(1.8,w,51),"cream_panel"); box("sill",(3.4,0,83),(6.8,w,2),"white_paint"); box("in_sill",(-8,0,83),(4,w,2.4),"wood_orange",along=1); d=8*s
        for a_,b_ in((-w/2,d),(d,w/2)): frame(a_,b_,84,132)
    elif kind=="rib": box("panel",(1,0,84),(2,w,105),"cream_ribbed",rep=64)
    elif kind=="half":                                                          # solid on the viewer's left (flip 0) or right (flip 1)
        box("panel",(.9,s*37,57),(1.8,77,51),"cream_panel"); box("rib",(1.2,-s*38.5,84),(2.4,74,104),"cream_ribbed",rep=64); y0,y1=sorted((-1.5*s,75*s)); box("sill",(3,(y0+y1)/2,83),(6,y1-y0,2),"white_paint"); box("in_sill",(-8,(y0+y1)/2,83),(4,y1-y0,2.4),"wood_orange",along=1); ym=40*s
        for a_,b_ in(sorted((-1.5*s,ym)),sorted((ym,75*s))): frame(a_,b_,84,132)
    elif kind=="door":
        for y in(-67.5,67.5): box("panel",(.9,y,82),(1.8,16,102),"cream_panel")
    done(n)
def curtain(n,tx):
    start(); vs,fs,uv=[],[],[]
    for i in range(13): y=-13+i*26/12; x_=1.8*math.sin(i*2.1); vs+=[V((x_,y,0)),V((x_*.7,y*.9,84))]
    for i in range(12): j=2*i; f=(j,j+2,j+3,j+1); c=[(i/12,0),((i+1)/12,0),((i+1)/12,1.3),(i/12,1.3)]; fs+=[f,f[::-1]]; uv+=[c,c[::-1]]
    mesh("cloth",vs,fs,tx,uv); box("rod",(0,0,84.6),(1.4,30,1.4),"dark_metal"); done(n)
def chair(tx,z=0,x=0,legs=True):
    box("seat",(x,0,16.6+z),(15,15.5,1),tx,bev=.3); box("back",(x-7.8,0,26+z),(1,15.5,11),tx,(0,-9,0),bev=.3); box("neck",(x-7.4,0,19+z),(1,9,5),tx)
    if legs:
        for sx in(-1,1):
            for sy in(-1,1): beam("leg",(x+sx*6,sy*6.4,16.4+z),(x+sx*8.6,sy*7.6,z),1.5,tx,5)
def table(n,sx,sy,h,top,leg="dark_metal",t=1.1,r=1.4,extra=None):
    start(); box("top",(0,0,h),(sx,sy,t),top,along=1 if sy>=sx else 0,bev=.2)
    for a_ in(-1,1):
        for b_ in(-1,1): beam("leg",(a_*(sx/2-2),b_*(sy/2-2),0),(a_*(sx/2-2),b_*(sy/2-2),h-.4),r,leg,6)
    for a_ in(-1,1): box("rail",(a_*(sx/2-2),0,h-2),(1.2,sy-4,2),leg)
    if extra: extra()
    box("col",(0,0,h/2),(sx,sy,h)); done(n,SCALE)
def books(x,y0,y1,z,h=9):
    y=y0
    while y<y1-1.2: b=random.uniform(.8,2.1); q=h*random.uniform(.7,1); box("bk",(x,y+b/2,z+q/2),(6.5,b*.94,q),random.choice(("felt_blue","painted_red","paint_seatgreen","laminate_white","plastic_dark","timber_brown","plastic_yellow"))); y+=b+(random.uniform(1,5) if random.random()<.12 else 0)
def fit(n,lo,hi):
    """stretch what was just modelled to exactly these bounds, then save it"""
    P=[o.matrix_world@v.co for o in bpy.data.objects for v in o.data.vertices]; a=[min(p[i] for p in P) for i in range(3)]; b=[max(p[i] for p in P) for i in range(3)]; s=[(hi[i]-lo[i])/max(b[i]-a[i],1e-6) for i in range(3)]
    for o in bpy.data.objects:
        for v in o.data.vertices: q=o.matrix_world@v.co; v.co=V(tuple(lo[i]+(q[i]-a[i])*s[i] for i in range(3)))
        o.matrix_world=Matrix.Identity(4)
    done(n)
def sofa(n,tx,lo,hi,arm=5):
    start(); box("base",(2,0,9),(30,36,10),tx,bev=1.2); box("seat",(4,0,17),(27,27,7),tx,bev=1.6); box("back",(-12,0,26),(8,34,32),tx,(0,-8,0),bev=1.6)
    for s_ in(-1,1): box("arm",(2,s_*(18-arm/2),18),(30,arm,17),tx,bev=1.2); [box("foot",(x,s_*15,2),(2.4,2.4,4),"wood_beam") for x in(-10,14)]
    box("col",(2,0,11),(32,36,22)); box("col_b",(-12,0,28),(9,36,28)); fit(n,lo,hi)
def tab(n,lo,hi,top="laminate_brown",leg="dark_metal"):
    start(); sx,sy,h=(hi[i]-lo[i] for i in range(3)); cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2; box("top",(cx,cy,h-.9),(sx,sy,1.8),top,along=0 if sx>sy else 1,bev=.2); [box("leg",(cx+a_*(sx/2-3),cy+b_*(sy/2-3),(h-1.8)/2),(2.2,2.2,h-1.8),leg) for a_ in(-1,1) for b_ in(-1,1)]; box("col",(cx,cy,h/2),(sx,sy,h)); fit(n,lo,hi)
def shelfbooks(n,lo,hi,sd,along="x"):
    start(); random.seed(sd); L=hi[0]-lo[0] if along=="x" else hi[1]-lo[1]; books(0,0,L,0,hi[2])
    if along=="x":
        for o in bpy.data.objects: o.data.transform(Matrix.Rotation(-math.pi/2,4,"Z"))
    fit(n,lo,hi)
def carton(n,lo,hi,seed=1):
    start(); c=[(lo[i]+hi[i])/2 for i in range(3)]; s=[hi[i]-lo[i] for i in range(3)]; box("b",c,s,"cardboard"); box("tape",(c[0],c[1],hi[2]+.06),(s[0]*.98,2.4,.1),"laminate_white"); box("col",c,s); fit(n,lo,hi)
def legs_(D,W,H,w=2.4,m="timber_brown"): [box("leg",(x*(D/2-w),y*(W/2-w),H/2),(w,w,H),m,along=2) for x in(-1,1) for y in(-1,1)]
def tap(x,y,z,m="galvanised"): beam("tap",(x,y,z),(x,y,z+9),1,m,6); beam("sp",(x,y,z+9),(x+5,y,z+7.6),.9,m,6); box("h",(x,y,z+9.6),(1.6,3.4,.8),m)
def unit(W,ys): box("c",(0,0,18),(23,W,32),"laminate_white"); box("kick",(-1,0,1.6),(20,W-1,3.2),"plastic_dark"); box("top",(.4,0,35),(25,W,1.6),"laminate_brown",bev=.2); [(box("d",(11.8,y,18.6),(.7,w-1,29),"laminate_white"),box("h",(12.4,y,30),(.7,6,.9),"galvanised")) for y,w in ys]
def drum(c,r,h,m,ax=(0,0,1)): a=V(c); d=V(ax).normalized(); beam("sh",a,a+d*h,2*r,m,14); [beam("hp",a+d*t,a+d*(t+.8),2*r+.9,"galvanised",14) for t in(0,h-.8)]; beam("hd",a+d*h,a+d*(h+.15),2*r-.4,"laminate_white",14)
def bay_(n,w,gap,top):                                                                                        # wall section with a doorway `gap` wide, open from the floor (32) to `top`
    start(); box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("eave",(2,0,169.5),(4,w,13),"cream_panel")
    for s in(-1,1): m_=(gap/2+w/2)/2; box("pn",(.9,s*m_,96.5),(1.8,w/2-gap/2,133),"cream_panel"); box("bt",(2.3,s*(w/2-1.5),96.5),(1.4,3,133),"cream_panel")
    box("hd",(.9,0,(top+163)/2),(1.8,gap,163-top),"cream_panel"); done(n)
def lettering(tx,size,at,m_,ex=.15,font=None):
    cu=bpy.data.curves.new("t","FONT"); cu.body=tx; cu.size=size; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=ex; cu.resolution_u=2; o=bpy.data.objects.new("t",cu); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q=bpy.data.objects.new("txt",me); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(mat(m_)); me.transform(Matrix.Translation(at)@Matrix.Rotation(math.pi/2,4,"Z")@Matrix.Rotation(math.pi/2,4,"X")); me.uv_layers.new(name="UV") if not me.uv_layers else None; return q
def shield(r,x,m_): P=[(-1,1),(0,.82),(1,1),(1,-.1),(.62,-.75),(0,-1.2),(-.62,-.75),(-1,-.1)]; vs=[(x+q,-108+a*r,66+b*r) for q in(0,.8) for a,b in P]; n=len(P); mesh("sh",vs,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m_)
# ==== area 17: door leaves that swing (prop_door_rotating). Hinge on the origin, leaf along +Y, closed leaf in the plane x 0..4.4; window hole left open for shatter glass ====
def leaf(n,w,h,win=None,m="white_paint",knob=True):
    """win = (y0,y1,z0,z1) hole for the glass, which the map adds as func_shatterglass parented to the door"""
    start(); t=4.4; c=lambda y0,y1,z0,z1,k="leaf":(box(k,(t/2,(y0+y1)/2,(z0+z1)/2),(t,y1-y0,z1-z0),m),box("col_"+k,(t/2,(y0+y1)/2,(z0+z1)/2),(t,y1-y0,z1-z0)))
    if win:
        y0,y1,z0,z1=win; c(0,w,0,z0,"lo"); c(0,w,z1,h,"hi"); c(0,y0,z0,z1,"l"); c(y1,w,z0,z1,"r")
        for x in(-.3,t+.3): box("bead",(x,(y0+y1)/2,z0-.6),(.6,y1-y0+1.2,1.2),"white_paint"); box("bead",(x,(y0+y1)/2,z1+.6),(.6,y1-y0+1.2,1.2),"white_paint")
    else: c(0,w,0,h)
    if knob: [box("knob",(x,w-6,52),(3,2,6),"dark_metal") for x in(-1.5,t+1.5)]
    box("pl",(t+.25,w/2,30),(.5,w-12,40),"cream_panel"); done(n)
leaf("door_leaf_single",56,112,(11,45,66,100))
