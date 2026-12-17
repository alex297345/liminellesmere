from walk import *; from PIL import Image, ImageDraw
vmf,B=brushes("../maps/tf2_the.vmf"); lo,hi=(-3400,-5000,-16),(4200,700,304); g=Grid(B,lo,hi)
sp={t:[tuple(map(float,e["origin"].split())) for e in vmf.entities if e["classname"]=="info_player_teamspawn" and e["TeamNum"]==t] for t in"23"}
R,U=g.dist(sp["2"]),g.dist(sp["3"]); r,u=R.min(2),U.min(2); np.savez_compressed("dist.npz",r=r,u=u)
print("reach",np.isfinite(r).mean(),np.isfinite(u).mean())
both=np.isfinite(r)&np.isfinite(u); diff=np.where(both,r-u,np.inf); t=np.where(both,np.maximum(r,u),np.inf)
cand=np.argwhere((abs(diff)<60)); xy=cand*XY+g.lo[:2]; T=t[tuple(cand.T)]
for yb in range(-5000,700,250):
    m=(xy[:,1]>=yb)&(xy[:,1]<yb+250)
    if m.any(): i=np.argmin(np.where(m,T,1e9)); print("equal near y",yb,"->",xy[i],"dist",round(T[i]))
mid=g.cell((200,-1950,8)); print("at 200,-1950: red",r[mid[:2]],"blu",u[mid[:2]])
top=np.where(g.S[:,:,:22].any(2),21-np.argmax(g.S[:,:,:22][:,:,::-1],2),0)      # cut at 160 so roofs don't hide rooms
im=np.zeros(g.n[:2].tolist()+[3],np.uint8); im[...]=(top*11)[...,None].clip(0,235); w=np.isfinite(r)|np.isfinite(u); im[w,1]=np.minimum(im[w,1]+50,255); im[both&(abs(diff)<40)]=(255,255,0)
I=Image.fromarray(im.transpose(1,0,2)[::-1]); d=ImageDraw.Draw(I)
def P(x,y): return ((x-lo[0])/XY,(hi[1]-y)/XY)
for tt,c in(("2",(255,60,60)),("3",(80,140,255))):
    for s in sp[tt]: a,b=P(*s[:2]); d.ellipse((a-4,b-4,a+4,b+4),fill=c)
for x in range(-3000,4200,500): d.line((*P(x,hi[1]),*P(x,lo[1])),fill=(70,70,110)); d.text(P(x,hi[1]),str(x),fill=(255,255,255))
for y in range(-4500,700,500): d.line((*P(lo[0],y),*P(hi[0],y)),fill=(70,70,110)); d.text(P(lo[0],y),str(y),fill=(255,255,255))
I.save("C:/Users/alex2/AppData/Local/Temp/claude/s/236693849737/scratchpad/top.png")
