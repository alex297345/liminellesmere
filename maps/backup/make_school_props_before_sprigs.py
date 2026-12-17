"""blender -b -P make_school_props.py    builds the school's props from the video. 1 unit = 1 Hammer unit, origin on the ground."""
import bpy, math, random; from mathutils import Vector as V, Matrix
R="C:/Users/alex2/tf2-mapping/shared/"; mats={}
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
SCALE=1.3   # the map is built about 1.3x real-world inches, so furniture is modelled in inches and scaled to match
def done(n,k=1):
    for o in bpy.data.objects:
        if k!=1: o.data.transform(Matrix.Scale(k,4))
    bpy.ops.wm.save_as_mainfile(filepath=R+f"props/{n}.blend"); print("made",n)
P8=lambda r,z,o=0:[V((r*math.cos(math.pi*(2*k+1)/8+o),r*math.sin(math.pi*(2*k+1)/8+o),z)) for k in range(8)]
# ---- umbrellas: eight-sided canopy with sagging panels and steel ribs ----
for col in("red","teal"):
    start(); r,ze,zt=214,146,212; E=P8(r,ze); top=V((0,0,zt))
    for side in(0,1):
        vs,fs,uv=[],[],[]; dz=-.6*side
        for k in range(8):
            a,b=E[k],E[(k+1)%8]; G=[]
            for i in range(5):
                t=i/4
                for j in range(4):
                    s=j/3; p=top.lerp(a.lerp(b,s),t); p.z-=4*t*(1-t)*1.6+ (4*s*(1-s))*2.6*t-0; p=p*1 if i<4 else p-(a+b).normalized()*(4*s*(1-s))*7; G.append(len(vs)); vs.append(V((p.x,p.y,p.z+dz)))
            for i in range(4):
                for j in range(3):
                    q=[G[i*4+j],G[(i+1)*4+j],G[(i+1)*4+j+1],G[i*4+j+1]]; q=q[1:] if i==0 else q; q=[G[0]]+q[:2] if i==0 else q; q=q if not side else q[::-1]; fs.append(tuple(q)); uv.append([(vs[w].x/64,vs[w].y/64) for w in q])
        o=mesh("canopy%d"%side,vs,fs,"canvas_"+col,uv); [setattr(p,"use_smooth",True) for p in o.data.polygons]
    beam("pole",(0,0,0),(0,0,zt-1),6,"galvanised",10); beam("base",(0,0,0),(0,0,.6),15,"galvanised",8); beam("hub",(0,0,ze+6),(0,0,ze+11),9.5,"galvanised",8)
    for k in range(8): e=E[k]; beam(f"rib{k}",(0,0,zt-3),(e.x*.985,e.y*.985,ze-1.6),2.2,"galvanised",4); beam(f"strut{k}",(0,0,ze+8),(e.x*.52,e.y*.52,ze+(zt-ze)*.48-5),2,"galvanised",4)
    box("col_pole",(0,0,105),(6,6,210)); done("umbrella_"+col)
# ---- eight-sided picnic table ----
start(); h=27.5; a=h*math.tan(math.pi/8)
for i in range(8):
    y0=-h+i*h/4+.35; y1=y0+h/4-.7; lim=lambda y:h if abs(y)<=a else h-(abs(y)-a); vs=[(-lim(y0),y0),(lim(y0),y0),(lim(y1),y1),(-lim(y1),y1)]
    mesh(f"top{i}",[V((*p,z)) for z in(27.5,29) for p in vs],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"timber_green",along=0)
for k in range(4):
    M=Matrix.Rotation(k*math.pi/2,4,"Z")
    for j,y in enumerate((40,45.6)): o=box(f"seat{k}{j}",(0,y,17),(46 if not j else 51,5.2,1.6),"timber_green",along=0); o.data.transform(M)
    for s in(-1,1): o=beam(f"leg{k}{s}",(s*9,44,0),(s*9,12,27.5),3.6,"timber_green",4); o.data.transform(M)
for s in(-9,9): box(f"bx{s}",(s,0,14.6),(3,90,3.6),"timber_green",along=1); box(f"by{s}",(0,s,11.4),(90,3,3.6),"timber_green",along=0)
box("col_top",(0,0,28.2),(50,50,2)); box("col_mid",(0,0,13),(22,22,26))
for k in range(4): o=box(f"col_seat{k}",(0,43,9),(46,11,17.6)); o.data.transform(Matrix.Rotation(k*math.pi/2,4,"Z"))
done("picnic_table_oct",SCALE)
# ---- low timber bench on green brackets, 119 long, faces +X ----
start(); box("seat",(-.5,0,21.5),(14.5,119,2.6),"timber_brown",along=1,bev=.35); box("back",(-8,0,44.5),(2.6,119,9),"timber_brown",along=1,bev=.35); box("low",(-8,0,31),(2.2,119,4.5),"timber_brown",along=1)
for y in(-44,0,44): box(f"b{y}",(-6,y,24),(1.8,4,48),"green_paint"); box(f"a{y}",(-.5,y,19.5),(13,4,1.7),"green_paint"); beam(f"d{y}",(5,y,19),(-5.5,y,6),1.7,"green_paint",4); box(f"f{y}",(-4,y,.5),(9,5,1),"green_paint")
box("col_seat",(-.5,0,11.4),(14.5,119,22.8)); box("col_back",(-7.8,0,24.5),(3.2,119,49)); done("rail_bench")
# ---- wall sections, 163 wide, 0..176 high, stand proud of a wall at x=0 and face +X ----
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
bay("wall_bay_window_a","window",0); bay("wall_bay_window_b","window",1); bay("wall_bay_ribbed","ribbed",0)
start(); box("post",(7,0,88),(14,8,176),"painted_red",bev=.4); box("plate",(7,0,12),(13,8.8,18),"painted_red")
for s in(-1,1):
    for i in range(4):
        for j in range(3): box("bolt",(3+i*2.7,s*4.5,7+j*5),(1,.5,1),"galvanised")
box("foot",(7,0,1),(16,12,2),"concrete_agg"); box("col",(7,0,88),(14,8,176)); done("wall_post")
# ---- plants made of real leaf shapes (no transparent cards, so both games light them the same) ----
def blades(n,count,L,w,lean,m,spread=3):
    vs,fs,uv=[],[],[]
    for i in range(count):
        a=random.uniform(0,2*math.pi); l=L*random.uniform(.65,1); ln=lean*random.uniform(.35,1.1); d=V((math.cos(a),math.sin(a),0)); t=V((-d.y,d.x,0)); b=d*random.uniform(0,spread); k0=len(vs)
        for k in range(5): q=k/4; p=b+d*(l*math.sin(ln)*q**1.5)+V((0,0,l*(q*math.cos(ln*.55)-.32*ln*q**3))); hw=w/2*(1-q**2.2)+.05; vs+=[p-t*hw,p+t*hw]
        for k in range(4): j=k0+2*k; f=(j,j+1,j+3,j+2); u=random.random(); c=[(u,k/4),(u+.12,k/4),(u+.12,(k+1)/4),(u,(k+1)/4)]; fs+=[f,f[::-1]]; uv+=[c,c[::-1]]
    o=mesh(n,vs,fs,m,uv); return o
start(); blades("leaves",64,46,3.2,1.15,"leaf_green",5); done("plant_flax",SCALE)
start()
for cx,cy in((0,0),(13,7),(-12,9),(6,-13),(-9,-10)): 
    o=blades("l",34,17,2.2,1.25,"leaf_green",6); o.data.transform(Matrix.Translation((cx,cy,0)))
    for _ in range(5):
        fx,fy,fz=cx+random.uniform(-8,8),cy+random.uniform(-8,8),random.uniform(13,20); o=blades("f",7,2.1,1.3,1.35,"flower_red",.3); o.data.transform(Matrix.Translation((fx,fy,fz))); beam("stem",(fx*.8+cx*.2,fy*.8+cy*.2,0),(fx,fy,fz),.35,"leaf_green",3)
done("plant_redflower",SCALE)

# ==== area 2: the hall ====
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
ribbon("hall_window_long",398,80,3,5); ribbon("hall_window_end",200,92,2,4)
def screen(n,w,h):
    start(); box("b",(0,0,2),(3.4,w,4),"white_paint"); box("t",(0,0,h-2),(3.4,w,4),"white_paint"); box("m",(0,0,h*.36),(3.2,w,3),"white_paint"); k=max(2,round(w/26))
    for i in range(k+1): y=-w/2+1.5+(w-3)*i/k; box("v",(0,y,h/2),(3.4,3,h-8),"white_paint")
    pane(-w/2,w/2,4,h-4,.4,"glass_pale",u=(0,w/128)); pane(-w/2,w/2,4,h-4,-.4,"glass_pale",True,u=(0,w/128)); box("col",(0,0,h/2),(3.4,w,h)); done(n)
screen("glazed_screen_118",118,124); screen("glazed_screen_90",90,116)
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
doors("hall_doors_wide",134,103,19); doors("hall_doors_narrow",91,122,3)
# bushy multi-stemmed tree, about 230 high, to stand in the 20-high planters
start(); random.seed(21); tips=[]
for i in range(6):
    a=i*1.05+random.uniform(-.3,.3); p=V((random.uniform(-4,4),random.uniform(-4,4),0)); d=V((math.cos(a)*.34,math.sin(a)*.42,1))
    for k in range(4): q=p+d*random.uniform(26,36); beam("stem",p,q,5.2-k*1.1,"timber_brown",5); p=q; d=(d+V((random.uniform(-.35,.35)+math.cos(a)*.18,random.uniform(-.35,.35)+math.sin(a)*.24,0))).normalized(); tips.append(p) if k>0 else 0
vs,fs,uv=[],[],[]
for i in range(3000):
    while 1:
        c=V((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
        if .25<c.length<1: break
    b=random.choice(tips); c=V((c.x*38,c.y*44,c.z*42))+V((b.x*1.1,b.y*1.3,b.z*1.05)); c.x=max(min(c.x,66),-58)
    if c.z<38: continue
    u=V((random.gauss(0,1),random.gauss(0,1),random.gauss(-.2,.6))).normalized(); w=u.cross(V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1)))).normalized(); L,Wd=random.uniform(12,18),random.uniform(6,9); k=len(vs); vs+=[c-u*L*.5,c+w*Wd*.5,c+u*L*.5,c-w*Wd*.5]; h0=random.random(); t=[(h0,0),(h0+.12,.5),(h0+.06,1),(h0-.06,.5)]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+1,k)]; uv+=[t,t[::-1]]
mesh("leaves",vs,fs,"leaf_tree",uv); box("col_trunk",(0,0,45),(12,12,90)); done("planter_tree")
# round blue litter bin
start()
def ring(r,z,n=20): return [V((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)) for k in range(n)]
P=[(10.5,0),(13,36),(15,36.5),(15,40),(12,44),(4,46.5)]; vs=sum((ring(r,z) for r,z in P),[]); fs=[tuple(range(19,-1,-1)),tuple(range(100,120))]+[(i*20+k,i*20+(k+1)%20,(i+1)*20+(k+1)%20,(i+1)*20+k) for i in range(5) for k in range(20)]
mesh("bin",vs,fs,"plastic_blue"); box("slot",(13.5,0,41.5),(5,12,4),"asphalt"); box("col",(0,0,23),(22,22,46)); done("bin_blue")

# ==== area 3: north side ====
for w in(151,166): bay(f"wall_bay_{w}_a","window",0,w); bay(f"wall_bay_{w}_b","window",1,w); bay(f"wall_bay_{w}_ribbed","ribbed",0,w)
def leafcloud(n,blobs,count,L,Wd,tex,flat=.5):
    """leaf cards scattered on the shells of ellipsoid blobs [(centre, radii)]"""
    vs,fs,uv=[],[],[]; tot=sum(b[1][0]*b[1][1]+b[1][0]*b[1][2] for b in blobs)
    for c,rd in blobs:
        for _ in range(int(count*(rd[0]*rd[1]+rd[0]*rd[2])/tot)):
            q=V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); k=random.uniform(.72,1.04); p=V(c)+V((q.x*rd[0],q.y*rd[1],q.z*rd[2]))*k
            if any(sum(((p[j]-V(c2)[j])/r2[j])**2 for j in range(3))<.45 for c2,r2 in blobs if c2!=c): continue
            t=(q.orthogonal().normalized()*random.uniform(-1,1)+q.cross(q.orthogonal()).normalized()*random.uniform(-1,1)-V((0,0,.5))).normalized(); s=(q*flat+t.cross(q)).cross(t).normalized(); s=t.cross(q+V((random.gauss(0,.35),random.gauss(0,.35),random.gauss(0,.35)))).normalized(); l,w=L*random.uniform(.75,1.25),Wd*random.uniform(.75,1.25); i=len(vs); vs+=[p-t*l/2,p+s*w/2,p+t*l/2,p-s*w/2]; h=random.random(); u=[(h,0),(h+.14,.5),(h+.07,1),(h-.07,.5)]; fs+=[(i,i+1,i+2,i+3),(i+3,i+2,i+1,i)]; uv+=[u,u[::-1]]
    return mesh(n,vs,fs,tex,uv)
start(); random.seed(8)                       # broad round shade tree, about 450 high
B=[((0,0,262),(205,198,160))]+[((math.cos(a)*132,math.sin(a)*126,z-14),(100,98,84)) for a,z in((.3,205),(1.5,190),(2.6,215),(3.7,195),(4.8,210),(5.7,235))]+[((30,-20,355),(95,95,82)),((-50,40,335),(90,88,80))]
leafcloud("leaves",B,7200,25,16,"leaf_big")
beam("trunk",(0,0,0),(3,-2,92),25,"timber_brown",9); beam("root",(0,0,0),(0,0,10),36,"timber_brown",9)
for i in range(7): a=i*.9; q=V((math.cos(a)*62,math.sin(a)*62,170+random.uniform(-15,35))); beam("limb",(2,-1,78+i*3),q,11,"timber_brown",6); beam("limb2",q,q+V((math.cos(a+.3)*46,math.sin(a+.3)*46,55)),6,"timber_brown",5)
box("col_trunk",(0,0,70),(24,24,140)); done("tree_big",1.25)
start(); random.seed(9); leafcloud("leaves",[((0,0,115),(118,112,110)),((-48,20,190),(74,72,100)),((46,-14,225),(80,76,110)),((6,4,320),(66,64,104))],5200,20,10,"leaf_dark"); beam("trunk",(0,0,0),(0,0,200),16,"timber_brown",7); box("col",(0,0,120),(90,90,240)); done("tree_conifer")
start(); random.seed(10); leafcloud("leaves",[((0,0,52),(38,38,50))],1500,11,7,"leaf_dark"); beam("trunk",(0,0,0),(0,0,40),7,"timber_brown",6); box("col",(0,0,48),(54,54,90)); done("bush_clipped")
start()                                       # dry tussock grass
blades("t",110,34,1.7,1.25,"timber_brown",5); done("plant_tussock",SCALE)
def fence(n,w,h,gate=False,fr="paint_darkgreen"):
    start(); [beam("post",(0,y,0),(0,y,h+3),3.4,fr,8) for y in((-w/2+1.7,) if not gate else (-w/2+1.7,w/2-1.7))]; beam("rail",(0,-w/2,h),(0,w/2,h),2.6,fr,6); z0=0 if not gate else 108
    if gate: beam("head",(0,-w/2,108),(0,w/2,108),2.6,fr,6)
    q=mesh("link",[(0,-w/2,z0+1),(0,w/2,z0+1),(0,w/2,h),(0,-w/2,h)],[(0,1,2,3)],"chainlink",[[(0,z0/48),(w/48,z0/48),(w/48,h/48),(0,h/48)]]); q=mesh("link2",[(-.2,-w/2,z0+1),(-.2,w/2,z0+1),(-.2,w/2,h),(-.2,-w/2,h)],[(3,2,1,0)],"chainlink",[[(0,h/48),(w/48,h/48),(w/48,z0/48),(0,z0/48)]])
    if not gate: box("col",(0,0,h/2),(3,w,h))
    else: box("col_top",(0,0,(h+108)/2),(3,w,h-108))
    done(n)
fence("chainlink_120",120,156); fence("chainlink_gate",100,156,True)
start(); beam("body",(0,0,0),(0,0,39),9.5,"galvanised",16); beam("rim",(0,0,39),(0,0,41),10.5,"galvanised",16); beam("foot",(0,0,0),(0,0,1.5),12,"galvanised",16); box("col",(0,0,20),(9,9,41)); done("fountain_steel")
for nm,body,lid in(("wheelie_bin_yellow","plastic_dark","plastic_yellow"),("wheelie_bin_green","plastic_green","plastic_green")):
    start(); vs=[V((sx*a,sy*b,z)) for z,a,b in((3,9.5,8.5),(38,12.5,11)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; mesh("body",vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],body); box("lid",(1,0,40),(28,24,4),lid,bev=1.2); box("lip",(13,0,37),(3,23,3),lid)
    for y in(-9,9): M=Matrix.Translation((-10,y,4.2)); beam("wheel",(-10,y-1.2,4.2),(-10,y+1.2,4.2),8.4,"plastic_dark",12)
    box("handle",(-14,0,38),(2,18,2),body); box("col",(0,0,21),(25,22,42)); done(nm,SCALE*.95)
start()                                       # closed classroom doors with glass, to stand against a wall section
w=151; box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("panel",(.9,0,88),(1.8,w,114),"cream_panel"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("head",(2.4,0,135),(4.8,100,5),"white_paint")
for s in(-1,1):
    c=s*24; box("leaf",(2.2,c,82),(2.6,45.5,100),"white_paint"); mesh("g",[(3.6,c-15,86),(3.6,c+15,86),(3.6,c+15,124),(3.6,c-15,124)],[(0,1,2,3)],"glass_pale",[[(0,0),(.4,0),(.4,.5),(0,.5)]]); box("jamb",(2.4,s*49,83),(4.8,4,102),"white_paint"); box("pull",(4.4,s*4,76),(1.6,1.6,10),"dark_metal")
    mesh("cl",[(3,s*36-32,141),(3,s*36+32,141),(3,s*36+32,160),(3,s*36-32,160)],[(0,1,2,3)],"window_glass",[[(.45,.6),(.98,.6),(.98,1),(.45,1)]])
for y in(-69,69): box("clf",(2.4,y,150.5),(4.8,3,23),"white_paint")
for z in(140,161): box("clr",(2.4,0,z),(4.8,141,2.6),"white_paint")
box("col",(2.4,0,88),(4.8,w,176)); done("wall_bay_door")

# ==== hoops ====
start(); beam("pole",(0,0,0),(0,0,118),4.4,"galvanised",8); beam("arm",(0,0,114),(16,0,124),3,"galvanised",6); box("board",(17,0,132),(1.6,66,40),"white_paint"); box("frame",(18,0,124),(.4,22,15),"painted_red")
RG=[(27+9*math.cos(a),9*math.sin(a),118) for a in(2*math.pi*k/12 for k in range(12))]; [beam("ring",RG[k],RG[(k+1)%12],1.2,"painted_red",5) for k in range(12)]; box("col",(0,0,60),(5,5,120)); box("col_board",(17,0,132),(2,66,40)); done("hoop_basketball",SCALE)
start(); beam("pole",(0,0,0),(0,0,122),4,"white_paint",8); RG=[(9+7.5*math.cos(a),7.5*math.sin(a),120) for a in(2*math.pi*k/12 for k in range(12))]; [beam("ring",RG[k],RG[(k+1)%12],1,"galvanised",5) for k in range(12)]; box("col",(0,0,61),(5,5,122)); done("hoop_netball",SCALE)

# ==== area 5: the centre ====
def bay_open(n,w):
    """wall section around a real opening (z 68-124): plinth, panel, window frame, small top windows"""
    start(); box("plinth",(1.2,0,15),(2.4,w,30),"painted_red"); box("panel",(.9,0,49),(1.8,w,38),"cream_panel"); box("mid",(.9,0,131),(1.8,w,14),"cream_panel"); box("eave",(2,0,169.5),(4,w,13),"cream_panel"); box("sill",(3.4,0,67),(6.8,w,2.4),"white_paint"); box("head",(2.4,0,125.5),(4.8,w,3),"white_paint")
    for y in(-w/2+1.6,0,w/2-1.6): box("bar",(2.4,y,96),(4.8,3.2,56),"white_paint")
    for y0,y1 in((-w/2,-4),(-4,w/2)):
        for z in(140,161): box("f",(2.4,(y0+y1)/2,z),(4.8,y1-y0,3),"white_paint")
        for y in(y0+1.6,y1-1.6): box("f",(2.4,y,150.5),(4.8,3.2,20),"white_paint")
        pane(y0+3,y1-3,141,160,1.6,"window_glass",u=(.45,.98),v=(.62,1))
    box("col_low",(2.4,0,34),(4.8,w,68)); box("col_top",(2.4,0,150),(4.8,w,52)); done(n)
bay_open("wall_bay_151_open",151); screen("glazed_screen_163",163,121); doors("library_doors",117,109,11)
start(); Q=[V(p) for p in((210,240,232),(273,-300,150),(-214,-310,144),(-290,215,226))]; N_=9; G={}; vs=[]        # four-cornered shade sail, edges pulled inwards
for i in range(N_+1):
    for j in range(N_+1):
        u,v=i/N_,j/N_; p=Q[0].lerp(Q[1],u).lerp(Q[3].lerp(Q[2],u),v); c=sum(Q,V((0,0,0)))/4; e=max(4*u*(1-u)*(2*v-1)**6,4*v*(1-v)*(2*u-1)**6); p=p.lerp(V((c.x,c.y,p.z)),.17*e); p.z-=16*(4*u*(1-u))*(4*v*(1-v)); G[i,j]=len(vs); vs.append(p)
F=[(G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]) for i in range(N_) for j in range(N_)]
for k,f in(("sail",F),("sail2",[q[::-1] for q in F])):
    o=mesh(k,[p+V((0,0,-.7 if k=="sail2" else 0)) for p in vs],f,"canvas_cream",[[(vs[w].x/64,vs[w].y/64) for w in q] for q in f]); [setattr(p,"use_smooth",True) for p in o.data.polygons]
for q in Q:
    o=(q-sum(Q,V((0,0,0)))/4); o.z=0; o.normalize(); t=q+o*16+V((0,0,8)); beam("post",(t.x+o.x*10,t.y+o.y*10,0),t,6,"galvanised",8); beam("wire",t,q,1,"dark_metal",4); b=V((t.x+o.x*10,t.y+o.y*10,0)); box("col_post",(b.x,b.y,q.z/2),(7,7,q.z))
done("shade_sail")
start(); random.seed(31); vs,fs,uv=[],[],[]                                                                 # clipped hedge, 110 long, 84 deep, 52 high
L_,D_,H_=110,84,52
for _ in range(3000):
    f=random.choices((0,1,2),(L_*D_,2*L_*H_,2*D_*H_))[0]; s=random.choice((-1,1)); j=random.uniform(-5,2.5)
    if f==0: p,n=V((random.uniform(-D_/2,D_/2),random.uniform(-L_/2,L_/2),H_+j)),V((0,0,1))
    elif f==1: p,n=V((s*(D_/2+j),random.uniform(-L_/2,L_/2),random.uniform(2,H_))),V((s,0,0))
    else: p,n=V((random.uniform(-D_/2,D_/2),s*(L_/2+j*.4),random.uniform(2,H_))),V((0,s,0))
    n=(n+V((random.gauss(0,.45),random.gauss(0,.45),random.gauss(.25,.45)))).normalized(); t=(V((0,0,1))-n*n.z+V((random.gauss(0,.5),random.gauss(0,.5),0))).normalized(); w=t.cross(n).normalized(); l,b=random.uniform(5,8),random.uniform(2.4,3.8); k=len(vs); vs+=[p-t*l/2,p+w*b/2,p+t*l/2,p-w*b/2]; h=random.random(); c=[(h,0),(h+.1,.5),(h+.05,1),(h-.05,.5)]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+1,k)]; uv+=[c,c[::-1]]
mesh("leaves",vs,fs,"leaf_hedge",uv); box("core",(0,0,H_/2-2),(D_-9,L_-5,H_-8),"leaf_dark"); box("col",(0,0,H_/2),(D_,L_,H_)); done("hedge_block")
start(); random.seed(12); B=[((0,0,232),(118,114,100))]+[((math.cos(a)*76,math.sin(a)*72,z),(66,64,62)) for a,z in((.2,186),(1.5,196),(2.8,180),(4.1,200),(5.2,186))]
leafcloud("leaves",B,4300,17,14,"leaf_maroon"); beam("trunk",(0,0,0),(2,1,104),13,"timber_brown",8); [beam("limb",(1,0,88),(math.cos(a)*46,math.sin(a)*46,168),6,"timber_brown",5) for a in(.4,1.9,3.3,4.9)]; box("col_trunk",(0,0,64),(14,14,128)); done("tree_maple",1.15)
start(); random.seed(14); B=[((0,0,230),(108,104,96)),((40,-30,180),(62,60,56)),((-46,28,186),(64,60,58)),((8,52,176),(58,54,50)),((-18,-54,200),(58,56,54))]
leafcloud("leaves",B,3300,22,8,"leaf_tree"); beam("trunk",(0,0,0),(-4,3,116),11,"timber_grey",8); [beam("limb",(-3,2,96),(math.cos(a)*44,math.sin(a)*44,172),5,"timber_grey",5) for a in(.9,2.4,3.9,5.4)]; box("col_trunk",(0,0,64),(12,12,128)); done("tree_light",1.1)
start(); random.seed(17)                                                                                     # cabbage tree: forked trunk, spiky heads
H2=[(0,0,178),(46,18,206),(-40,26,192),(12,-46,214),(-14,-22,236)]; beam("trunk",(0,0,0),(0,0,112),13,"timber_grey",8)
for h in H2:
    beam("fork",(0,0,104),h,7.5,"timber_grey",6); o=blades("head",58,46,4,1.75,"leaf_big",1.5); o.data.transform(Matrix.Translation(h)); o=blades("skirt",16,34,4,2.9,"timber_brown",1.5); o.data.transform(Matrix.Translation((h[0],h[1],h[2]-2)))
box("col_trunk",(0,0,60),(13,13,120)); done("tree_cabbage",1.1)
start()                                                                                                      # ordinary picnic table
for i in range(5): box("top",(-11.6+i*5.8,0,28.4),(5.4,66,1.6),"timber_grey",along=1)
for s in(-1,1):
    for x in(24,30): box("seat",(s*x,0,16.6),(5.4,66,1.6),"timber_grey",along=1)
    for y in(-23,23): beam("leg",(s*21,y,0),(s*8,y,27.6),3.4,"timber_grey",4)
    box("col_seat",(s*27,0,8.8),(12,66,17.6))
for y in(-23,23): box("bar",(0,y,14.6),(62,2,4),"timber_grey"); box("brace",(0,y,26.6),(27,2,3),"timber_grey")
box("col_top",(0,0,14.6),(29,66,29.2)); done("picnic_table_long",SCALE)
start(); box("top",(0,0,28.6),(60,108,2.8),"concrete_agg"); box("net",(0,0,33),(60,1.4,6),"galvanised"); [box("leg",(0,y,13.6),(34,7,27.2),"concrete_agg") for y in(-32,32)]; box("col",(0,0,15),(60,108,30)); done("table_tennis_concrete",SCALE)

# ==== area 6: the asphalt court ====
start()                                                                                                      # planter seat, 119 long, faces +X: weathered seat, green back rail
for x in(-3.6,2.6): box("slat",(x,0,16.6),(5.6,119,1.8),"timber_grey",along=1)
box("back",(-9.6,0,30),(2,119,6.4),"paint_seatgreen",along=1)
for y in(-46,0,46): box("post",(-8,y,16.5),(3,3.4,33),"paint_seatgreen"); box("arm",(-1,y,14.6),(14,3,2.2),"paint_seatgreen"); box("leg",(3.4,y,7),(3,3,14),"paint_seatgreen")
box("col_seat",(-.6,0,8.8),(13,119,17.6)); box("col_back",(-9,0,17),(3,119,34)); done("seat_planter")
start(); random.seed(41); leafcloud("leaves",[((0,0,190),(52,50,118)),((8,4,270),(34,34,60)),((-6,-4,120),(46,46,50))],3600,15,10,"leaf_yellow"); beam("trunk",(0,0,0),(0,0,170),10,"timber_grey",8); box("col_trunk",(0,0,60),(11,11,120)); done("tree_columnar")
for n_,tx_,sd_ in(("shrub_green","leaf_fern",43),):
    start(); random.seed(sd_); leafcloud("leaves",[((0,0,34),(42,40,34)),((24,10,30),(28,28,28)),((-22,-12,30),(30,28,29))],1500,10,5,tx_); box("col",(0,0,26),(50,50,52)); done(n_)
start(); random.seed(44)                                                                                     # tree fern: arching fronds over a brown skirt
beam("trunk",(0,0,0),(0,0,96),15,"timber_brown",9)
for i in range(15):
    a=i*2*math.pi/15+random.uniform(-.1,.1); d=V((math.cos(a),math.sin(a),0)); t=V((-d.y,d.x,0)); L_=random.uniform(72,92); vs,fs,uv=[],[],[]
    P_=[V((0,0,96))+d*(L_*q)+V((0,0,34*math.sin(q*2.5)-34*q*q)) for q in(k/9 for k in range(10))]
    for k in range(9):
        for s_ in(-1,1):
            for m_ in(0,.5):
                p=P_[k].lerp(P_[k+1],m_); wd=20*math.sin(math.pi*min(1,(k+m_+1.2)/10.5))**.8; j=len(vs); e=p+t*s_*wd+d*5-V((0,0,5)); w=d*2.6; vs+=[p-w,p+w,e+w*.3,e-w*.3]; u=random.random(); c=[(u,0),(u+.08,0),(u+.06,1),(u+.02,1)]; fs+=[(j,j+1,j+2,j+3),(j+3,j+2,j+1,j)]; uv+=[c,c[::-1]]
    mesh("frond",vs,fs,"leaf_fern",uv)
o=blades("skirt",46,62,6,2.75,"timber_brown",5); o.data.transform(Matrix.Translation((0,0,92))); box("col_trunk",(0,0,48),(15,15,96)); done("tree_fern",1.1)
start(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=15); o=bpy.context.object; random.seed(45)
for v in o.data.vertices: v.co*=random.uniform(.82,1.12); v.co.z=v.co.z*.72+8; v.co.y*=1.25
o.data.materials.append(mat("stone")); box("col",(0,0,8),(24,30,16)); done("boulder")
start()                                                                                                      # three open timber steps up to a door, facing +X
for k in range(3): box("tread",(6+k*-11+22,0,9.6+k*9.6),(12,62,2.2),"deck_grey",along=1); box("rs",(6+k*-11+22,-27,(9.6+k*9.6)/2),(9,3,9.6+k*9.6),"timber_grey"); box("rs",(6+k*-11+22,27,(9.6+k*9.6)/2),(9,3,9.6+k*9.6),"timber_grey"); box("col%d"%k,(6+k*-11+22,0,(10.7+k*9.6)/2),(12,62,10.7+k*9.6))
done("timber_steps")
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
for n_,s_ in(("l",1),("r",-1)):                                                                                # half window, half ribbed sheet: ribbed on the viewer's left (l) or right (r)
    shell(); box("rib",(1.2,-s_*40,84),(2,70,104),"cream_ribbed",rep=64); box("trim",(1.9,-s_*4,81.5),(3.6,3,99),"white_paint")
    for a_,b_,u_ in((-2,40,(1.35,.65)),(40,75,(.45,.98))): y0,y1=sorted((s_*a_,s_*b_)); light(y0,y1,84,132,u=u_)
    done("wall_bay_151_half_"+n_)
for n_,s_,m_ in(("l",1,"cream_panel"),("r",-1,"cream_ribbed")):                                                # glazed door at one end, panel on the viewer's left (l) or ribbed sheet on the right (r)
    shell(); box("rib",(1.2,-s_*26,84),(2,98,104),m_,rep=64)
    for c_,w_ in((s_*38,30),(s_*62,18)):
        for z0,z1 in((32,80),(80,133)): light(c_-w_/2,c_+w_/2,z0,z1,f=4.2)
    box("pull",(5.6,s_*25.5,78),(1.8,1.6,9),"dark_metal"); done("wall_bay_glassdoor_"+n_)
shell()                                                                                                       # glazed double doors with a half-height window each side, behind the porches
for c_ in(-19,19):
    for z0,z1 in((32,80),(80,133)): light(c_-19,c_+19,z0,z1,f=5)
for s_ in(-1,1): y0,y1=sorted((s_*40,s_*74)); light(y0,y1,82,133); box("pull",(5.8,s_*3.5,78),(1.8,1.6,9),"dark_metal")
done("wall_bay_porch")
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
        mesh("leaves",vs,fs,tx,uv)
    box("core",(0,0,H_/2-3),(D_-11,L_-9,H_-9),"leaf_maroon" if tex=="leaf_maroon" else "leaf_dark"); box("col",(0,0,H_/2),(D_,L_,H_)); done(n)
clipped("hedge_red",112,66,86,3000,"leaf_maroon",51,1.05,8); clipped("hedge_tall",128,60,154,4600,"leaf_hedge",52,1.05,7,("canvas_cream",420,.5)); clipped("hedge_green",112,58,104,3200,"leaf_fern",53,1,5)
fence("chainlink_gate_low",92,62,fr="galvanised")
start(); random.seed(55)                                                                                      # young, open tree: thin leaders with loose leaves
beam("trunk",(0,0,0),(2,1,150),6,"timber_grey",7); top=[(2,1,330),(34,12,262),(-30,20,276),(8,-36,250),(-16,-22,212),(26,28,206)]
for q in top: beam("limb",(1,0,70+random.uniform(0,50)),q,2.6,"timber_grey",5)
leafcloud("leaves",[((2,1,300),(26,26,62)),((30,11,236),(30,28,44)),((-27,18,246),(28,28,46)),((7,-32,222),(28,30,40)),((-12,-16,180),(34,34,34)),((22,24,176),(30,30,32))],1150,15,8,"leaf_tree"); box("col_trunk",(0,0,64),(8,8,128)); done("tree_young")

# ==== area 7: the front ====
clipped("hedge_ivy",128,52,142,3600,"leaf_fern",61,1.5,8)
start(); random.seed(62); leafcloud("leaves",[((0,0,22),(34,32,22)),((20,10,20),(22,22,19)),((-20,-8,20),(24,23,19))],1300,7,4.5,"leaf_yellow"); box("col",(0,0,17),(42,42,34)); done("shrub_yellow")
start(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=26); o=bpy.context.object; random.seed(63); from mathutils import noise as _n
for v in o.data.vertices: v.co*=1+.28*_n.noise(v.co*.06)+.1*_n.noise(v.co*.16); v.co.z=v.co.z*.8+15; v.co.y*=1.15
o.data.materials.append(mat("stone")); L=o.data.uv_layers.active.data
for l in o.data.loops: c=o.data.vertices[l.vertex_index].co; L[l.index].uv=(c.x/50+c.z/90,c.y/50+c.z/60)
box("col",(0,0,16),(40,46,32)); done("boulder_big")
start(); beam("pole",(0,0,0),(0,0,440),13,"timber_grey",8); box("arm",(0,0,405),(6,96,6),"timber_grey",along=1); box("arm2",(0,0,360),(5,70,5),"timber_grey",along=1)
for y in(-42,-20,20,42): beam("ins",(0,y,408),(0,y,418),4,"white_paint",6)
box("col",(0,0,100),(12,12,200)); done("power_pole")
start(); beam("pole",(0,0,0),(0,0,128),3.4,"white_paint",8); box("sign",(2,0,118),(1.4,20,26),"white_paint"); box("band",(2.9,0,124),(.4,17,9),"paint_darkgreen"); box("col",(0,0,64),(4,4,128)); done("bus_stop")
start(); box("panel",(0,0,30),(26,64,60),"cream_panel"); box("glass",(13.4,0,32),(.6,54,46),"glass_pale"); box("lid",(0,0,61.5),(31,70,3),"galvanised"); box("leg",(0,0,1),(22,60,2),"dark_metal"); box("col",(0,0,31),(28,66,62)); done("hose_cabinet")
start(); random.seed(64); blades("leaves",92,84,6.4,1.05,"leaf_flax",9); done("plant_flax_big",SCALE)
start(); random.seed(65)                                                                                      # tall upright cabbage tree: several straight trunks, shaggy heads, narrow enough to stand beside a wall
for (x0,y0),(x1,y1),z_,w_ in(((0,0),(-4,3),286,11),((7,-8),(15,-19),226,9),((-8,6),(-19,17),246,9)):
    beam("trunk",(x0,y0,0),(x1,y1,z_),w_,"timber_brown",8)
    o=blades("head",100,42,4.6,1.75,"leaf_big",1.5); o.data.transform(Matrix.Translation((x1,y1,z_))); o=blades("head2",60,38,4.6,1.2,"leaf_big",1.5); o.data.transform(Matrix.Translation((x1,y1,z_+2))); o=blades("skirt",70,62,5,2.95,"timber_brown",2.5); o.data.transform(Matrix.Translation((x1,y1,z_-1)))
for a_ in(0,1): q_=[v.co[a_]*1.1 for o in bpy.data.objects for v in o.data.vertices]; print("cabbage tall","xy"[a_],min(q_),max(q_))
box("col_trunk",(0,0,70),(26,28,140)); done("tree_cabbage_tall",1.1)

# ==== area 8: west ground, canteen, woodchip yard ====
bay("wall_bay_166_plain","plain",0,166)
start(); random.seed(71); blades("leaves",230,44,1.9,1.15,"leaf_yellow",7); done("plant_grass_gold",SCALE)
start(); random.seed(72); leafcloud("leaves",[((0,0,14),(62,54,14)),((34,20,12),(36,34,12)),((-32,-18,13),(38,34,12))],1500,12,8,"leaf_fern"); done("groundcover_green")

# ==== area 9: courtyards ====
start()                                                                                                      # slatted bench with a back, 80 long, faces +X (stands in for the Inferno bench in TF2)
for k in range(4): box("seat",(-7+k*5.2,0,17.2),(4.4,80,1.8),"timber_grey",along=1)
for z in(25,32): box("back",(-11.4+(z-25)*-.12,0,z),(1.8,80,5),"timber_grey",along=1)
for y in(-32,32): box("leg",(0,y,8),(18,3,16),"paint_darkgreen"); box("up",(-11.5,y,18),(3,3,36),"paint_darkgreen")
box("col",(0,0,9),(22,80,18)); box("col_b",(-11.5,0,27),(3,80,18)); done("court_bench")
def steel(n,pts,h=40):
    start(); Z=[(x,y,z) for x,y,z in pts]; a,b=V(Z[0]),V(Z[1]); L=(b-a).length; k_=max(1,round(L/62))
    for i in range(k_+1): q=a.lerp(b,i/k_); beam("post",q,q+V((0,0,h)),2.2,"galvanised",6)
    for q in(h,h*.52): beam("bar",a+V((0,0,q)),b+V((0,0,q)),2.2,"galvanised",6)
    c=(a+b)/2+V((0,0,h/2)); s=(abs(b.x-a.x)+2.5,abs(b.y-a.y)+2.5,h)
    if abs(a.z-b.z)<1: box("col",c,s)
    done(n)
steel("rail_128",[(0,0,0),(0,-130,0)]); steel("rail_24",[(0,0,0),(24,0,0)],42); steel("rail_stair_36",[(0,0,0),(36,0,24)],42)
start(); box("leaf",(2.2,0,56),(4.4,56,112),"white_paint"); box("pl",(4.6,0,30),(.5,44,44),"cream_panel"); pane(-17,17,66,100,4.9,"glass_pale",u=(0,.4),v=(0,.5)); box("knob",(6,-22,52),(3,2,6),"dark_metal"); box("col",(2.2,0,56),(4.4,56,112)); done("door_single")
start(); random.seed(91); leafcloud("leaves",[((-12,-10,11),(50,52,14)),((8,6,13),(28,30,12)),((-34,-26,12),(26,28,12))],1500,11,6,"leaf_fern"); done("shrub_viburnum")
clipped("hedge_156",154,54,70,3900,"leaf_hedge",92,1,5)
start()                                                                                                      # sapling with a green plastic guard
random.seed(93); beam("trunk",(0,0,0),(3,2,150),3,"timber_grey",6); beam("limb",(1,1,70),(-22,12,168),1.8,"timber_grey",5); beam("limb",(2,1,90),(24,-14,176),1.8,"timber_grey",5)
leafcloud("leaves",[((2,2,172),(34,32,44)),((-20,12,150),(24,22,30)),((22,-13,148),(24,22,34))],520,13,6.5,"leaf_tree")
for k in range(4): a_=k*math.pi/2; box("guard",(math.cos(a_)*7,math.sin(a_)*7,11),(14 if k%2 else .6,.6 if k%2 else 14,22),"guard_green")
done("tree_sapling",.7)

# ==== area 10: street side, from Street View ====
start(); random.seed(101)                                                                                     # silver birch: white trunk, hanging twigs
beam("trunk",(0,0,0),(6,2,250),8,"white_paint",7); beam("trunk2",(6,2,250),(4,0,400),4.5,"timber_grey",6); tips=[]
for i in range(13):
    a=i*2.4; z=130+i*20; r_=78-i*3.6; q=(math.cos(a)*r_*.6,math.sin(a)*r_*.6,z+46); e=(math.cos(a)*r_,math.sin(a)*r_,z+6); beam("limb",(5,1,z),q,2.4,"timber_grey",5); beam("twig",q,e,1.3,"timber_grey",4); tips.append((e,(20,20,44)))
leafcloud("leaves",tips+[((4,0,390),(26,26,50))],2100,11,6,"leaf_tree"); box("col_trunk",(2,0,64),(9,9,128)); done("tree_birch")
start(); random.seed(102)                                                                                     # tall open redwood with a flared trunk
beam("trunk",(0,0,0),(0,0,70),44,"timber_brown",10); beam("trunk2",(0,0,60),(0,0,620),26,"timber_brown",9); bl=[]
for i in range(26):
    a=i*2.39; z=120+i*19; r_=170*(1-(i/27))**.8+16; q=(math.cos(a)*r_,math.sin(a)*r_,z+r_*.08); beam("limb",(0,0,z),q,5,"timber_brown",5); bl.append(((q[0]*.72,q[1]*.72,q[2]-4),(r_*.42+12,r_*.42+12,17)))
leafcloud("leaves",bl+[((0,0,640),(24,24,54))],5200,19,7,"leaf_dark"); box("col_trunk",(0,0,64),(34,34,128)); done("tree_redwood")
start(); beam("pole",(0,0,0),(0,0,330),5,"galvanised",8); P_=[(0,0,330),(8,0,352),(26,0,362),(48,0,364)]
for a,b in zip(P_,P_[1:]): beam("arm",a,b,3.4,"galvanised",6)
box("lamp",(56,0,363),(22,9,5),"galvanised"); box("col",(0,0,64),(6,6,128)); done("lamp_post")
start()                                                                                                      # white tubular entrance gate, 190 long along +Y, hung at the origin
beam("post",(0,0,0),(0,0,58),9,"white_paint",8)
for z0,z1 in((48,54),(12,12)): beam("rail",(0,4,z0),(0,190,z1),4,"white_paint",6)
for k in range(1,6): y=4+k*37; beam("bar",(0,y,12),(0,y,48+6*y/190),2,"white_paint",5)
box("foot",(0,186,6),(10,12,12),"white_paint"); box("col",(0,97,30),(6,190,56)); done("gate_white")
start()                                                                                                      # bicycle rack, 180 long along Y
for k in range(13): y=-84+k*14; beam("hoop",(-10,y,0),(-2,y,30),1.8,"galvanised",5); beam("hoop2",(-2,y,30),(10,y+6,0),1.8,"galvanised",5)
beam("bar",(-2,-90,30),(-2,90,30),2,"galvanised",5); box("col",(0,0,16),(16,180,30)); done("bike_rack")

# ==== interiors ====
start(); bpy.ops.object.text_add(); o=bpy.context.object; o.data.body="LIMINELLESMERE COLLEGE"; o.data.font=bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf"); o.data.size=1; o.data.extrude=.03; o.data.align_x="CENTER"; o.data.space_character=1.12; o.data.resolution_u=2   # raised white letters, faces +X
bpy.ops.object.convert(target="MESH"); o=bpy.context.object; xs=[v.co.x for v in o.data.vertices]; ys=[v.co.y for v in o.data.vertices]; kx=452/(max(xs)-min(xs)); ky_=21/(max(ys)-min(ys)); mx_=(max(xs)+min(xs))/2; my_=(max(ys)+min(ys))/2
for v in o.data.vertices: q=v.co.copy(); v.co=V((.8+q.z*27,(q.x-mx_)*kx,(q.y-my_)*ky_))
o.data.materials.clear(); o.data.materials.append(mat("white_paint")); L=(o.data.uv_layers.active or o.data.uv_layers.new(name="UV")).data
for l in o.data.loops: c=o.data.vertices[l.vertex_index].co; L[l.index].uv=(c.y/64,c.z/64)
done("sign_liminellesmere")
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
open_bay("open_bay_a","win"); open_bay("open_bay_b","win",1); open_bay("open_bay_ribbed","rib"); open_bay("open_bay_half_l","half"); open_bay("open_bay_half_r","half",1); open_bay("open_bay_door","door"); doors("room_doors",117,99,11)
def curtain(n,tx):
    start(); vs,fs,uv=[],[],[]
    for i in range(13): y=-13+i*26/12; x_=1.8*math.sin(i*2.1); vs+=[V((x_,y,0)),V((x_*.7,y*.9,84))]
    for i in range(12): j=2*i; f=(j,j+2,j+3,j+1); c=[(i/12,0),((i+1)/12,0),((i+1)/12,1.3),(i/12,1.3)]; fs+=[f,f[::-1]]; uv+=[c,c[::-1]]
    mesh("cloth",vs,fs,tx,uv); box("rod",(0,0,84.6),(1.4,30,1.4),"dark_metal"); done(n)
curtain("curtain_grey","curtain_grey"); curtain("curtain_rose","curtain_rose")
def chair(tx,z=0,x=0,legs=True):
    box("seat",(x,0,16.6+z),(15,15.5,1),tx,bev=.3); box("back",(x-7.8,0,26+z),(1,15.5,11),tx,(0,-9,0),bev=.3); box("neck",(x-7.4,0,19+z),(1,9,5),tx)
    if legs:
        for sx in(-1,1):
            for sy in(-1,1): beam("leg",(x+sx*6,sy*6.4,16.4+z),(x+sx*8.6,sy*7.6,z),1.5,tx,5)
start(); chair("plastic_chairblue"); box("col",(0,0,8.5),(15,15,17)); box("col_b",(-8,0,24),(2,15,16)); done("chair_blue",SCALE)
start(); [chair("plastic_chairblue",k*4.4,-k*1.3,k==0) for k in range(7)]; box("col",(-4,0,22),(20,16,44)); done("chair_stack_blue",SCALE)
start(); [chair("plastic_dark",k*4.4,-k*1.2,k==0) for k in range(6)]; box("col",(-4,0,20),(20,16,40)); done("chair_stack_black",SCALE)
def table(n,sx,sy,h,top,leg="dark_metal",t=1.1,r=1.4,extra=None):
    start(); box("top",(0,0,h),(sx,sy,t),top,along=1 if sy>=sx else 0,bev=.2)
    for a_ in(-1,1):
        for b_ in(-1,1): beam("leg",(a_*(sx/2-2),b_*(sy/2-2),0),(a_*(sx/2-2),b_*(sy/2-2),h-.4),r,leg,6)
    for a_ in(-1,1): box("rail",(a_*(sx/2-2),0,h-2),(1.2,sy-4,2),leg)
    if extra: extra()
    box("col",(0,0,h/2),(sx,sy,h)); done(n,SCALE)
table("table_blue",24,48,27,"laminate_blue"); table("table_white",24,48,28,"laminate_white"); table("table_work",48,60,33,"laminate_brown","plastic_dark",2,2.6); table("desk_small",18,24,27,"laminate_brown")
start()                                                                                                      # two trapezium tables pushed together into a hexagon
H6=[V((30*math.cos(k*math.pi/3),30*math.sin(k*math.pi/3),0)) for k in range(6)]; mesh("top",[p+V((0,0,z)) for z in(26.5,27.6) for p in H6],[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)],"laminate_brown"); box("seam",(0,0,27.62),(58,.4,.1),"dark_metal")
for p in H6: beam("leg",p*.9,p*.9+V((0,0,26.6)),1.4,"galvanised",6)
box("col",(0,0,13.8),(46,50,27.6)); done("table_hex",SCALE)
start(); beam("seat",(0,0,24),(0,0,25.2),13,"laminate_brown",12)
for k in range(4): a=math.pi/4+k*math.pi/2; beam("leg",(math.cos(a)*5,math.sin(a)*5,24),(math.cos(a)*8,math.sin(a)*8,0),1.1,"galvanised",5); b=a+math.pi/2; beam("ring",(math.cos(a)*6.9,math.sin(a)*6.9,9),(math.cos(b)*6.9,math.sin(b)*6.9,9),.8,"galvanised",4)
box("col",(0,0,12.6),(11,11,25.2)); done("stool_lab",SCALE)
start(); beam("body",(0,0,0),(2,0,0),27,"plastic_dark",24); R_=[V((2.1,13*math.cos(2*math.pi*k/24),13*math.sin(2*math.pi*k/24))) for k in range(24)]; mesh("face",R_,[tuple(range(24))],"dartboard",[[(.5+p.y/26,.5+p.z/26) for p in R_]]); done("dartboard")
start(); box("case",(0,0,2),(13,50,4),"plastic_dark",bev=.4); mesh("keys",[(6.2,-23.5,4.1),(6.2,23.5,4.1),(0.6,23.5,4.1),(0.6,-23.5,4.1)],[(0,1,2,3)],"piano_keys",[[(0,1),(1,1),(1,0),(0,0)]]); box("panel",(-3.6,0,4.15),(4,40,.3),"galvanised"); box("col",(0,0,2),(13,50,4)); done("keyboard_piano",SCALE)
start(); box("body",(0,0,21),(22,54,42),"wood_orange",along=2); box("lid",(0,0,42.6),(24,56,1.4),"wood_beam",along=1); box("shelf",(14,0,26),(10,52,3),"wood_beam",along=1); mesh("keys",[(18.6,-24,27.6),(18.6,24,27.6),(12.4,24,27.6),(12.4,-24,27.6)],[(0,1,2,3)],"piano_keys",[[(0,1),(1,1),(1,0),(0,0)]]); box("col",(2,0,21.5),(30,56,43)); done("piano_upright",SCALE)
start(); box("bin",(0,0,7),(15,22,14),"laminate_white",bev=.4); box("rim",(0,0,14),(16.5,23.5,1.2),"laminate_white"); box("label",(7.7,0,7),(.2,8,7),"paint_darkgreen"); box("col",(0,0,7),(15,22,14)); done("box_recycle",SCALE)
start()                                                                                                      # hanging fluorescent trough, origin at the ceiling
for y in(-22,22): beam("wire",(0,y,0),(0,y,-22),.6,"dark_metal",4)
box("body",(0,0,-24),(5,60,4),"dark_metal"); mesh("wing",[(-3,-30,-23),(-9,-30,-29),(-9,30,-29),(-3,30,-23),(3,-30,-23),(9,-30,-29),(9,30,-29),(3,30,-23)],[(0,1,2,3),(3,2,1,0),(4,7,6,5),(5,6,7,4)],"dark_metal"); beam("tube",(0,-28,-27.6),(0,28,-27.6),1.8,"laminate_white",6); done("light_trough",1.15)

# ==== interiors, part 2 ====
open_bay("open_bay166_a","win",0,166); open_bay("open_bay166_b","win",1,166); open_bay("open_bay166_ribbed","rib",0,166); open_bay("open_bay166_door","door",0,166)
def books(x,y0,y1,z,h=9):
    y=y0
    while y<y1-1.2: b=random.uniform(.8,2.1); q=h*random.uniform(.7,1); box("bk",(x,y+b/2,z+q/2),(6.5,b*.94,q),random.choice(("felt_blue","painted_red","paint_seatgreen","laminate_white","plastic_dark","timber_brown","plastic_yellow"))); y+=b+(random.uniform(1,5) if random.random()<.12 else 0)
start(); random.seed(121)                                                                                    # low bookcase, 48 long, faces +X
for y in(-23.4,0,23.4): box("side",(0,y,20),(11,1.2,40),"wood_orange",along=2)
for z in(1,14,27,39.4): box("shelf",(0,0,z),(11,48,1.2),"wood_orange",along=1)
box("bk_",(-5.2,0,20),(.5,48,40),"wood_beam")
for z in(1.6,14.6,27.6): books(-.5,-22.6,-1,z); books(-.5,1,18 if z>20 else 22.6,z)
box("col",(0,0,20),(11,48,40)); done("bookcase_low",SCALE)
start(); box("body",(0,0,36),(18,36,72),"laminate_white",bev=.3); box("gap",(9.1,0,38),(.3,.5,64),"plastic_dark")                    # tall two-door cupboard
for s_ in(-1,1): box("knob",(9.8,s_*2.6,38),(1.2,.8,5),"dark_metal")
box("col",(0,0,36),(18,36,72)); done("cupboard_tall",SCALE)
start(); box("top",(0,0,28.5),(28,56,1.4),"laminate_brown",along=1,bev=.2); box("mod",(0,0,15),(1,50,24),"wood_orange",along=1)        # teacher's desk
for s_ in(-1,1): box("ped",(0,s_*20,14),(25,14,28),"wood_orange",along=2); [box("dr",(-12.8,s_*20,5+k*8.6),(.5,12.6,7.6),"laminate_brown") for k in range(3)]
box("col",(0,0,14.6),(28,56,29.2)); done("desk_teacher",SCALE)
start(); box("base",(0,0,17),(24,72,34),"laminate_white"); box("top",(0,0,34.8),(26,74,1.6),"galvanised"); box("bowl",(1,0,35.7),(14,20,.3),"dark_metal"); beam("tap",(-8,0,35),(-8,0,45),1.4,"galvanised",6); beam("spout",(-8,0,45),(0,0,44),1.2,"galvanised",6)
for k in range(4): y=-27+k*18; box("door",(12.2,y,17),(.5,16.6,29),"cream_panel"); box("h",(12.8,y+6,26),(.8,.8,4),"dark_metal")
box("col",(0,0,17.8),(26,74,35.6)); done("sink_bench",SCALE)
start(); box("base",(0,0,.8),(9,11,1.6),"plastic_dark"); box("neck",(-1,0,4),(2,3,6),"plastic_dark"); box("scr",(0,0,13),(1.6,20,13),"plastic_dark"); box("pic",(.9,0,13.2),(.2,18.4,11),"felt_black"); box("kb",(11,0,.6),(6,17,1.1),"plastic_dark"); box("col",(2,0,9),(10,20,18)); done("computer_flat",SCALE)
start(); beam("can",(0,0,0),(0,0,15),11,"plastic_dark",12); beam("rim",(0,0,15),(0,0,15.6),12,"plastic_dark",12); box("col",(0,0,7.8),(11,11,15.6)); done("bin_small",SCALE)
start(); beam("face",(0,0,0),(1.6,0,0),12,"laminate_white",20); beam("rim",(-.1,0,0),(.9,0,0),13.4,"plastic_dark",20); box("hr",(1.7,1.3,1.1),(.2,3.6,.5),"plastic_dark",(38,0,0)); box("mn",(1.8,-.4,2.4),(.2,.4,5),"plastic_dark",(8,0,0)); done("clock_wall",SCALE)

# ==== furnished rooms: TF2 versions of the CS2 models in the library, office, sports shed, hall and canteen ====
def fit(n,lo,hi):
    """stretch what was just modelled to exactly these bounds, then save it"""
    P=[o.matrix_world@v.co for o in bpy.data.objects for v in o.data.vertices]; a=[min(p[i] for p in P) for i in range(3)]; b=[max(p[i] for p in P) for i in range(3)]; s=[(hi[i]-lo[i])/max(b[i]-a[i],1e-6) for i in range(3)]
    for o in bpy.data.objects:
        for v in o.data.vertices: q=o.matrix_world@v.co; v.co=V(tuple(lo[i]+(q[i]-a[i])*s[i] for i in range(3)))
        o.matrix_world=Matrix.Identity(4)
    done(n)
for sd in(1,2,3):                                                                                           # full-height bookcase, faces +X
    start(); random.seed(200+sd)
    for y in(-25.4,0,25.4): box("side",(0,y,43.5),(13.6,1.2,87),"wood_orange",along=2)
    box("bk_",(-6.4,0,43.5),(.6,52,87),"wood_beam")
    for k in range(7): z=1+k*14.2; box("shelf",(0,0,z),(13.4,52,1.2),"wood_orange",along=1); [books(1,y0+.8,y0+24.4-(random.uniform(4,14) if random.random()<.4 else 0),z+.7,11.6) for y0 in(-25,.4)] if k<6 else None
    box("col",(0,0,43.5),(13.6,52,87)); fit("bookcase_full_%d"%sd,(-7,-26.4,0),(7,26.4,87))
start(); box("top",(0,0,19),(30,60,1.6),"laminate_brown",along=1,bev=.3); [box("leg",(x,y,9),(2.2,2.2,18),"wood_beam") for x in(-12,12) for y in(-26,26)]; box("col",(0,0,10),(30,60,20)); fit("table_reading",(-15,-30,0),(15,30,20))
for n_,c_ in(("cushion_floor","upholstery_red"),("cushion_gold","upholstery_gold"),("cushion_sky","upholstery_sky")):
    start(); box("cush",(0,0,0),(31,31,11),c_,bev=2.5); box("col",(0,0,0),(31,31,11)); fit(n_,(-15.6,-15.6,-6),(15.6,15.6,6))
start(); chair("plastic_chairblue"); box("col",(0,0,8.5),(15,15,17)); box("col_b",(-8,0,24),(2,15,16)); fit("chair_library",(-16,-13.2,0),(16,13.2,48))
def sofa(n,tx,lo,hi,arm=5):
    start(); box("base",(2,0,9),(30,36,10),tx,bev=1.2); box("seat",(4,0,17),(27,27,7),tx,bev=1.6); box("back",(-12,0,26),(8,34,32),tx,(0,-8,0),bev=1.6)
    for s_ in(-1,1): box("arm",(2,s_*(18-arm/2),18),(30,arm,17),tx,bev=1.2); [box("foot",(x,s_*15,2),(2.4,2.4,4),"wood_beam") for x in(-10,14)]
    box("col",(2,0,11),(32,36,22)); box("col_b",(-12,0,28),(9,36,28)); fit(n,lo,hi)
sofa("armchair_lobby","upholstery_green",(-18.6,-17.5,0),(18.6,17.5,45)); sofa("couch_small","upholstery_red",(-16,-21.4,0),(19,21.4,43))
start(); beam("seat",(0,0,33),(0,0,36),18,"upholstery_red",14); beam("stem",(0,0,3),(0,0,33),2.4,"galvanised",8); beam("base",(0,0,0),(0,0,2),18,"galvanised",14); box("col",(0,0,18),(16,16,36)); fit("stool_round",(-11,-10,0),(11,10,36))
start(); box("crt",(-6,4,15),(16,17,15),"laminate_white",bev=.8); box("scr",(2.3,4,15.4),(.5,13.6,11),"window_glass"); box("foot",(-5,4,5.5),(9,9,3),"laminate_white"); box("case",(-8,4,2.2),(20,18,4),"laminate_white",bev=.3); box("kb",(10,4,.8),(7,18,1.4),"laminate_white",bev=.2); box("keys",(10,4,1.6),(5.4,16.4,.4),"plastic_dark"); box("col",(-6,4,12),(18,18,24)); fit("computer_crt",(-24,-12,0),(14,19.6,25.4))
start(); box("scr",(0,0,15),(2,21,15),"plastic_dark"); box("pic",(1.1,0,15.2),(.2,19.4,13),"felt_black"); box("neck",(-1,0,5),(2,4,8),"plastic_dark"); box("base",(0,0,.6),(10,13,1.2),"plastic_dark"); box("col",(0,0,12),(6,21,24)); fit("monitor_flat",(-5.4,-11,0),(5.4,11,25))
start(); box("case",(0,0,12),(26,11,24),"plastic_dark",bev=.4); box("drive",(13.1,0,19),(.3,8,2),"galvanised"); box("drive2",(13.1,0,15.6),(.3,8,2),"galvanised"); beam("btn",(13,0,9),(13.6,0,9),2,"galvanised",8); box("col",(0,0,12),(26,11,24)); fit("pc_tower",(-13,-5.6,0),(13,5.4,24))
start()                                                                                                      # long counter desk, 198 by 72, open side at +Y
box("front",(0,-20,19),(198,4,38),"wood_orange",along=0); box("top",(0,-9,38.6),(198,30,2),"laminate_brown",along=0); box("work",(0,2,28),(190,24,1.6),"laminate_white",along=0)
for s_ in(-1,1): box("wing",(s_*89,14,19),(20,66,38),"wood_orange",along=2); box("wtop",(s_*89,14,38.6),(22,68,2),"laminate_brown",along=1); box("col%d"%s_,(s_*89,14,19.6),(20,66,39.2))
box("col",(0,-10,19.6),(160,28,39.2)); fit("desk_counter",(-99,-24,0),(99,48,40))
start(); box("tray",(0,0,1.5),(64,6.6,3),"laminate_white",bev=.4); box("wing",(0,0,-1),(62,6,2),"laminate_white"); beam("tube",(-30,0,-4.6),(30,0,-4.6),2.2,"light_glow",8); [box("cap",(x,0,-3.6),(2.4,4,4.4),"laminate_white") for x in(-30.4,30.4)]; fit("light_ceiling",(-32,-3.4,-7),(32,3.4,1))
def tab(n,lo,hi,top="laminate_brown",leg="dark_metal"):
    start(); sx,sy,h=(hi[i]-lo[i] for i in range(3)); cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2; box("top",(cx,cy,h-.9),(sx,sy,1.8),top,along=0 if sx>sy else 1,bev=.2); [box("leg",(cx+a_*(sx/2-3),cy+b_*(sy/2-3),(h-1.8)/2),(2.2,2.2,h-1.8),leg) for a_ in(-1,1) for b_ in(-1,1)]; box("col",(cx,cy,h/2),(sx,sy,h)); fit(n,lo,hi)
tab("table_bar",(-24,-15,0),(24,15,29)); tab("table_long_a",(-25,-50,0),(25,47,33),"wood_orange","wood_beam"); tab("table_patio",(-19,-64,0),(19,64,31),"timber_grey","timber_grey"); tab("table_conference",(-32,-64,0),(32,64,38))
start(); box("seat",(1,0,17),(15,16,1.2),"plastic_dark",bev=.2); box("back",(-8,0,31),(1.2,16,9),"plastic_dark",(0,-8,0))
for s_ in(-1,1): beam("l1",(-10,s_*8.6,37),(9,s_*8.6,0),1.1,"galvanised",6); beam("l2",(7,s_*7.8,17),(-9,s_*7.8,0),1.1,"galvanised",6)
box("col",(0,0,9),(16,18,18)); fit("chair_folding",(-11,-10.6,0),(11,10.6,38))
start(); box("seat",(0,0,24),(1,16,14),"plastic_dark"); box("back",(0,0,39),(1,16,9),"plastic_dark"); [beam("l",(0,s_*9,0),(0,s_*9,47),1.1,"galvanised",6) for s_ in(-1,1)]; box("col",(0,0,23.5),(3,20,47)); fit("chair_folded",(-3,-11,0),(1,11,47))
start(); box("seat",(0,0,19),(19,19,4),"upholstery_green",bev=1); box("back",(-9,0,34),(3,17,20),"upholstery_green",(0,-6,0),bev=.8); beam("stem",(0,0,3),(0,0,17),2.4,"plastic_dark",8); [beam("arm",(0,0,3),(math.cos(k*1.2566)*12,math.sin(k*1.2566)*12,1.4),2.2,"plastic_dark",5) for k in range(5)]; box("col",(0,0,11),(20,20,22)); box("col_b",(-9,0,33),(4,18,24)); fit("chair_office_swivel",(-13,-13,0),(13,13,47))
def shelfbooks(n,lo,hi,sd,along="x"):
    start(); random.seed(sd); L=hi[0]-lo[0] if along=="x" else hi[1]-lo[1]; books(0,0,L,0,hi[2])
    if along=="x":
        for o in bpy.data.objects: o.data.transform(Matrix.Rotation(-math.pi/2,4,"Z"))
    fit(n,lo,hi)
shelfbooks("books_a",(-8,-10.6,0),(10,0,14),31); shelfbooks("books_b",(-12,-9.6,0),(12,1,14),32); shelfbooks("books_c",(-5,-45,0),(5,0,14),33,"y"); shelfbooks("books_d",(-5,-28,0),(9,0,13),34,"y"); shelfbooks("books_e",(-8,-6,0),(7,6,12),35)
start(); [box("f",(0,0,z),(28,3,2.4),"wood_beam") for z in(0,24)]; [box("f",(x,0,12),(2.4,3,26),"wood_beam") for x in(-12.8,0,12.8)]; box("g",(0,0,12),(26,.3,22),"glass_clear"); fit("window_wood_24",(-14.4,-1.6,-3),(14.4,1.6,25))
for n_,lo_,hi_ in(("pane_128",(-.3,-29,-33),(.3,29,33)),("pane_152_a",(-.3,-35,-29),(.3,35,29)),("pane_152_b",(-.3,-16.5,-13),(.3,16.5,13)),("pane_32",(-.3,-11.5,-33),(.3,11.5,33)),("pane_office",(-.3,-28,-52),(.3,28,52)),("pane_84",(-.3,-42,-34),(.3,42,34)),("pane_break",(-.3,-20,-38),(.3,20,38))):
    start(); box("g",(0,0,0),(1,10,10),"glass_clear"); box("col",(0,0,0),(1,10,10)); fit(n_,lo_,hi_)
start(); box("body",(0,0,42),(48,38,84),"painted_red",bev=.6); mesh("front",[(-22,-19.3,10),(22,-19.3,10),(22,-19.3,80),(-22,-19.3,80)],[(0,1,2,3)],"vending_front",[[(0,0),(1,0),(1,1),(0,1)]]); box("col",(0,0,42),(48,38,84)); fit("vending_machine",(-24,-22.6,0),(24,18,84))
start(); box("body",(0,0,0),(23,96,42),"laminate_white",bev=.3); [box("d",(11.8,-36+k*24,0),(.6,22.6,39),"cream_panel") for k in range(4)]; box("col",(0,0,0),(23,96,42)); fit("cabinet_wall",(-11.6,-48,-21),(11.6,48,21))
start(); box("s",(0,0,-7),(1.4,28,13),"paint_darkgreen"); [mesh("f%d"%s_,[(s_*.8,-s_*13.4,-13),(s_*.8,s_*13.4,-13),(s_*.8,s_*13.4,-1),(s_*.8,-s_*13.4,-1)],[(0,1,2,3)],"exit_sign",[[(0,.25),(1,.25),(1,.75),(0,.75)]]) for s_ in(1,-1)]; box("r",(0,0,-.3),(1.4,4,.6),"dark_metal"); fit("exit_sign_hung",(-1,-14,-14),(1,14,0))
def carton(n,lo,hi,seed=1):
    start(); c=[(lo[i]+hi[i])/2 for i in range(3)]; s=[hi[i]-lo[i] for i in range(3)]; box("b",c,s,"cardboard"); box("tape",(c[0],c[1],hi[2]+.06),(s[0]*.98,2.4,.1),"laminate_white"); box("col",c,s); fit(n,lo,hi)
for n_,lo_,hi_ in(("box_office",(-17,-17,0),(17,17,34)),("box_small",(-8,-12.5,0),(8,12.5,10)),("box_big",(-16,-16,0),(16,16,33)),("box_card",(-8.6,-10.6,0),(8.6,10.6,21)),("box_food",(-14,-22,0),(14,22,33))): carton(n_,lo_,hi_)
start(); random.seed(77); [box("b%d"%k,(random.uniform(-5,5)+(-11 if k%2 else 11),random.uniform(-3,3)+(k//2%2*26-13),9.5+19*(k//4)),(24,26,19),"cardboard",(0,0,random.uniform(-7,7))) for k in range(10)]; box("col",(0,0,29),(48,54,58)); fit("box_stack",(-25,-28.5,0),(25,28.5,59))
start(); box("rack",(0,0,48),(32,48,96),"plastic_dark",bev=.5); [box("u",(16.2,0,8+k*9),(.4,42,7),"galvanised" if k%3 else "dark_metal") for k in range(10)]; box("col",(0,0,48),(32,48,96)); fit("server_rack",(-16,-24,0),(16,24,96))
start(); box("case",(0,0,12),(22,23,23),"plastic_dark",bev=.8); box("scr",(11.2,0,14),(.5,18,14),"window_glass"); box("col",(0,0,12),(22,23,23)); fit("tv_crt",(-11.6,-12,0),(11.6,12,24))
start(); box("leaf",(0,30,55),(4,60,110),"cream_panel"); box("kn",(3.4,54,50),(3,2,6),"dark_metal"); box("kn2",(-3.4,54,50),(3,2,6),"dark_metal"); box("col",(0,30,55),(4,60,110)); fit("door_hinged",(-5.4,0,0),(5.4,60,110))
start(); beam("rod",(0,0,20),(0,0,43),1.2,"dark_metal",6); box("shade",(0,0,14),(64,15,5),"dark_metal"); box("glow",(0,0,11),(60,11,1),"light_glow"); box("g2",(0,0,.5),(10,3,1),"dark_metal"); fit("light_pendant",(-32.5,-7.6,0),(32.5,7.6,43))
