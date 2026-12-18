"""Outer edges, from the aerial: sheds and containers beside the eastern driveway, the western neighbours' garage, carport and trees, the strip on the field, trees behind the courts."""
import random
def shed(M,x0,x1,y0,y1,h,roofs,wall,door=None):
    """gabled shed with its ridge along x; roofs = colours of the low-y and high-y slopes; door = (side "x-"/"x+", colour)"""
    m=(y0+y1)/2; t=h+(y1-y0)*.16; M.box((x0,y0,-4),(x1,y1,h),wall,128)
    for a,b,c in((y0-10,m,roofs[0]),(m,y1+10,roofs[1])):
        lo=(h-1) if a<m else t; hi=t if a<m else h-1; v=[(x,y,z+q) for q in(0,6) for x,y,z in((x0-8,a,lo),(x1+8,a,lo),(x1+8,b,hi),(x0-8,b,hi))]; M.poly(v,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[2,3,7,6],[1,2,6,5],[3,0,4,7]],[c]*6,64)
    for x in(x0,x1-4):
        v=[(q,y,z) for q in(x,x+4) for y,z in((y0,h-1),(y1,h-1),(m,t-1))]; f=[[0,2,1],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]
        try: M.poly(v,f,[wall]*5,128)
        except AssertionError: M.poly(v,[q[::-1] for q in f],[wall]*5,128)
    if door: s,c=door; x=x0-1.6 if s=="x-" else x1; M.box((x,m-58,0),(x+1.6,m+58,h-22),c,64); [M.box((x-.6,m-62+k*120,0),(x+2.2,m-58+k*120,h-18),"white_paint",64) for k in(0,1)]; M.box((x-.6,m-62,h-22),(x+2.2,m+62,h-18),"white_paint",64)
def container(M,x0,x1,y0,y1,c,h=124):
    M.box((x0,y0,3),(x1,y1,h),c,64); [M.box((x-3,y-3,0),(x+3,y+3,h+2),"dark_metal",64) for x in(x0+1,x1-1) for y in(y0+1,y1-1)]; m=(y0+y1)/2; [M.beam((x0-2,m+d,10),(x0-2,m+d,h-8),1.6,1.6,"galvanised") for d in(-14,-6,6,14)]
def build(M):
    r=random.Random(15); T=lambda n,x,y,k=0:M.prop(n,(x+r.uniform(-30,30),y+r.uniform(-30,30),0),r.uniform(0,360),bakelighting=0)
    # ---- beside the eastern driveway ----
    shed(M,4746,5148,242,578,112,("cream_ribbed","corrugated_grey"),"cream_ribbed",("x+","corrugated_grey")); shed(M,4791,5187,604,944,108,("cream_ribbed","roof_red"),"siding",("x+","white_paint"))
    container(M,4791,5148,986,1140,"white_paint"); container(M,4821,5231,1520,1672,"cream_ribbed"); shed(M,4716,5267,1696,2000,116,("cream_ribbed","paint_darkgreen"),"siding",("x+","paint_darkgreen"))
    M.box((4716,2253,-4),(5207,2685,2),"paving_dark",128)
    for k in range(5): M.box((4876+k*52,2080,0),(4920+k*52,2140,20+(k*7)%16),"white_paint",64)                  # pale stacked things in a row
    for k in range(7): M.box((4510+(k%2)*10,560+k*104,0),(4580,650+k*104,16+(k*11)%22),("timber_brown","planks","timber_grey")[k%3],64)      # brown stacks along the long building
    M.prop("wheelie_bin_green",(4690,1010,0),180); M.prop("wheelie_bin_yellow",(4690,1060,0),170)
    # ---- western neighbours ----
    x0,x1,y0,y1=-3668,-3110,-5233,-4841; M.box((x0,y0,-4),(x1,y1,112),"siding",128); M.box((x0-14,y0-14,112),(x1+14,y1+14,120),"corrugated_grey",64)
    for x in(-3560,-3290): M.box((x-90,y0-1.6,0),(x+90,y0,92),"white_paint",64)
    M.box((-3480,-6990,-3),(-3300,-5233,1.6),"gravel",128)
    M.box((-5610,-5420,104),(-5341,-4965,111),"corrugated_grey",64); [M.box((x-3,y-3,0),(x+3,y+3,104),"timber_brown",64) for x in(-5600,-5351) for y in(-5410,-5192,-4975)]; M.box((-5590,-6990,-3),(-5380,-4970,1.6),"gravel",128)
    for x,y in((-3600,-4680),(-4050,-4650),(-4500,-4700),(-4950,-4680),(-5400,-4660),(-6200,-4680)): T(r.choice(("tree_big","tree_conifer","tree_big")),x,y)
    for y in(-6750,-6350,-5900,-5450,-5050): T(r.choice(("tree_big","tree_light","tree_conifer")),-5120,y)
    for x in(-3750,-4150,-4600): T(r.choice(("tree_light","tree_big")),x,-6760)
    for x in(-5850,-6250,-6550): T("tree_big",x,-6780)
    for x,y in((-7300,-6800),(-7750,-6850),(-8250,-6750),(-8700,-6850),(-9250,-6750),(-9800,-6850),(-10350,-6750),(-7250,-6250),(-8350,-6250),(-8900,-6300),(-9500,-6200),(-10200,-6250),(-7300,-5700),(-7700,-5650),(-9000,-5700),(-9700,-5650),(-10350,-5700),(-7350,-5150),(-7850,-5050),(-8400,-5200),(-8950,-5100),(-9500,-5150),(-10100,-5050),(-7500,-4680),(-8100,-4650),(-8700,-4680),(-9300,-4660),(-9950,-4700),(-10450,-4650)): T(r.choice(("tree_big","tree_big","tree_conifer","tree_light")),x,y)
    T("tree_maple",-8300,-5650); T("tree_maple",-3350,-3850) if 0 else None
    for i in(2917,2918,2944): M.paint(i,"timber_grey",96,maybe=True)
    # ---- field and behind the courts ----
    M.box((-5500,3920,-4),(-5440,4960,1.2),"concrete_agg",128)                                                # pale strip on the aerial, taken for a cricket pitch
    for x,y in((520,5380),(300,5800),(620,6150),(250,6500),(560,6850),(180,7150)): T("tree_big",x,y)
    # ---- across the street (Street View, July 2023): rough paddock, trees and scrub on the verge, new paling fence with roofs behind ----
    return        # the far side of the street is now built in school_20_street.py; the lines below are the first version
    G="grass_lawn"; M.box((-10760,-10150,-4),(5790,-10144,94),"ply_honey",128); [M.box((x,-10144,-4),(x+7,-10140,96),"planks",64) for x in range(-10700,5790,260)]; M.box((-10760,-10144,70),(5790,-10141,75),"planks",64); M.box((-10760,-10144,18),(5790,-10141,23),"planks",64)
    for k in range(17):
        x=-10300+k*960+r.uniform(-120,120); w=r.uniform(420,620); M.box((x,-10380,-4),(x+w,-10230,100),r.choice(("siding","cream_panel","concrete_agg")),128); v=[(q,y,z) for q in(x-14,x+w+14) for y,z in((-10394,98),(-10216,98),(-10305,158))]; f=[[0,2,1],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]; c=r.choice(("roof_slate","corrugated_grey","roof_slate"))
        try: M.poly(v,f,[c]*5,64)
        except AssertionError: M.poly(v,[q[::-1] for q in f],[c]*5,64)
    for k in range(15): x=-9900+k*1080; T(r.choice(("tree_big","tree_light","tree_big","tree_conifer")),x+r.uniform(-200,200),-8120)
    for k in range(46): M.prop(r.choice(("shrub_green","plant_tussock","plant_grass_gold","shrub_yellow","plant_tussock","shrub_viburnum")),(-10500+k*350+r.uniform(-120,120),-8030+r.uniform(-70,60),0),r.uniform(0,360))
    for x in(2200,2310): M.box((x,-9500,0),(x+96,-9380,3),"planks",64)
    for k,(dx,z) in enumerate(((0,14),(30,14),(60,14),(90,14),(15,40),(45,40),(75,40),(30,66))): M.beam((2200+dx,-9560,z),(2200+dx,-9330,z),25,25,"concrete_agg",64)      # drain pipes stacked on the paddock
