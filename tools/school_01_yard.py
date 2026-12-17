"""Area 1: umbrella yard."""
X0=-544
def build(M):
    # placeholders out
    kill=list(range(4107,4115))+[4052,4116,4117,4147]+[i for i in range(4118,4147) if i in M.ids]+list(range(4338,4350))
    for i,e in M.ids.items():
        if e.type=="CMapEntity" and "weed" in (e["entity_properties"].get("model","") or ""):
            x,y,z=e["origin"]
            if -940<x<-540 and -680<y<1230: kill.append(i)
    M.remove(*kill)
    # ground and planters
    M.paint(2255,"brick_paver",56); M.paint(4076,"concrete_agg",192)
    M.box((-575,-664,-6),(-544,1212,1),"asphalt",128)                       # drain path between planter and wall
    for y0,y1 in((-664,-476),(1038,1212)): M.box((-929,y0,-6),(-575,y1,.5),"concrete_agg",192)   # plain concrete around the end planters
    M.paint(3732,"concrete_agg",192); M.paint(3731,"asphalt",256); M.paint(3733,"asphalt",256)
    for i in(4078,4079,4081,4082,4083,4084,4085,4086,4278): M.paint(i,"concrete_agg",128)
    for i in(4087,4089,4090): M.paint(i,"woodchip",80)
    for i in(4221,4222,4228,4229,4230): M.paint(i,"woodchip",80,old="dirt"); M.paint(i,"concrete_agg",128,old="plaster")
    # classroom wall
    M.paint(17,"cream_panel",128,normal=(-1,0,0)); M.paint(467,"painted_red",128,old="metal_basic_1")
    Y=[-668+171*k for k in range(12)]; Y[-1]=1212
    for y in Y: M.prop("wall_post",(X0,y,0),180)
    for k in range(11): M.prop("wall_bay_window_"+"ab"[k%2],(X0,(Y[k]+Y[k+1])/2,0),180)
    # furniture, north to south
    for y,c in((736,"red"),(328,"teal"),(-80,"red")): M.prop("umbrella_"+c,(-781,y,0))   # three, as the user confirmed
    for y,a in((532,8),(124,-5),(-290,3)): M.prop("picnic_table_oct",(-815,y,0),a)
    for k in range(12): M.prop("rail_bench",(-692,-382.5+119*k,0),180)
    for x in(-869.5,-750.5): M.prop("rail_bench",(x,1009,0),270); M.prop("rail_bench",(x,-461,0),90)
    # planting: flax by the building, red flowers beside it, the rest left as bare woodchip like the video
    for x,y,a in((-626,1020,10),(-634,962,70),(-622,1072,140),(-628,-455,200),(-700,-560,20),(-640,-600,90)): M.prop("plant_flax",(x,y,24),a)
    for i,(x,y) in enumerate(((-676,1062),(-702,1088),(-668,1106),(-716,1058),(-690,1130),(-650,1142),(-738,1084),(-676,-530),(-655,-505))): M.prop("plant_redflower",(x,y,24),i*47)
