"""Area 2: two-storey hall opposite the yard."""
F=-1184; N0,S0=540,-1052; XT,ZT,ZB=-1392,434,190                                  # facade plane; where the full-height front stops; top of slope; foot of slope
def build(M):
    M.remove(*[i for i,e in M.ids.items() if e.type=="CMapEntity" and -1210<e["origin"][0]<-1186 and e["origin"][2] in(304.,344.) and any(w in str(e["entity_properties"].get("model")) for w in("window_frame","office_window"))])
    trees=[i for i,e in M.ids.items() if e.type=="CMapEntity" and "tree_small_beech" in str(e["entity_properties"].get("model")) and -1120<e["origin"][0]<-1110 and -1000<e["origin"][1]<500]
    for i in trees: x,y,z=M.ids[i]["origin"]; M.prop("planter_tree",(x,y,18),(0,180)[int(y)%2] if 0 else 0)
    M.remove(*trees)
    # trim the front wall where the sloped ends begin
    for i,lo,hi in((1624,(-1200,-64,108),(F,N0,304)),(4393,(-1200,408,304),(F,N0,384)),(4391,(-1200,-64,384),(F,N0,396)),(4356,(-1200,S0,108),(F,-448,304)),(4360,(-1200,S0,304),(F,-920,384)),(1687,(-1200,S0,384),(F,-448,396))): M.resize(i,lo,hi)
    M.box((-1200,N0,108),(F,672,ZB),"cream_panel"); M.box((-1200,-1184,108),(F,S0,ZB),"cream_panel")
    # end walls: full height only behind the top of the slope, blue glazing beneath it
    M.resize(1628,(-1520,656,0),(-1200,672,ZB)); M.resize(2891,(-1572,-1184,0),(-1200,-1168,ZB))
    M.box((-1520,656,ZB),(XT,672,396),"cream_panel"); M.box((-1572,-1184,ZB),(XT,-1168,396),"cream_panel")
    for y0,y1 in((660,668),(-1180,-1172)):
        M.prism([(XT,ZB),(-1180,ZB),(XT,ZT-14)],y0,y1,["white_paint"]*3,"window_blue",150)
        for k in range(1,5): x=XT+k*42; M.box((x-1.5,y0-2,ZB),(x+1.5,y1+2,ZB+(ZT-ZB)*(1-(x-XT)/212)-12),"white_paint")
        M.box((XT,y0-3,ZB),(-1184,y1+3,ZB+6),"white_paint"); M.box((XT-2,y0-3,ZB),(XT+4,y1+3,ZT-12),"white_paint")
    # sloped ribbed ends, the cheek walls beside them, and a roof cut to suit
    for y0,y1 in((N0,684),(-1196,S0)): M.prism([(XT,ZT),(XT,ZT-18),(-1176,ZB-4),(-1162,ZB-4)],y0,y1,["cream_ribbed","cream_panel","painted_red","cream_ribbed"],"white_paint",64)
    for y0,y1 in((N0-9,N0-1),(S0+1,S0+9)): M.prism([(-1370,396),(-1200,212),(-1200,396)],y0,y1,["cream_panel"]*3,"cream_panel")
    M.remove(2997); ridge=(-2048,492)
    M.prism([(-2956,396),(-1140,396),(-1140,412),ridge,(-2956,412)],S0,N0,["cream_panel","painted_red","cream_ribbed","cream_ribbed","painted_red"],"cream_panel")
    for y0,y1 in((N0,716),(-1216,S0)): M.prism([(-2956,396),(XT,396),(XT,ZT),ridge,(-2956,412)],y0,y1,["cream_panel","cream_panel","cream_ribbed","cream_ribbed","painted_red"],"cream_panel")
    # paint
    for i in(1624,1670,1671,2965,2969,4356,4360,4388,4390,4391,4393,1687): M.paint(i,"cream_panel",160,normal=(1,0,0))
    for i in(1628,1629,1631,2893,3163,4062,4064,4068,4069,4070,4071,4072,4073,4074): M.paint(i,"cream_panel",160,normal=(0,1,0))
    for i in(1626,2891,2892): M.paint(i,"cream_panel",160,normal=(0,-1,0))
    for i in(3164,4214,2958,4056,4057,4212,4213,4216,4217): M.paint(i,"white_paint",128)
    M.box((F,S0,196),(F+.8,N0,198),"concrete_agg"); M.box((F,S0,0),(F+1,N0,7),"concrete_agg")                # floor line and plinth
    # windows
    M.prop("hall_window_long",(-1191,208.5,304)); M.prop("hall_window_long",(-1191,-721,304)); M.prop("hall_window_end",(-1512,675,276),90); M.box((-1680,790,82),(-1184,793,120),"glass_pale",128)
    # entrances: doors stand open so players can still use them
    M.prop("hall_doors_wide",(-1182,-256,0)); [M.prop("glazed_screen_90",(-1136,y,0),90) for y in(-328,-184)]
    M.prop("hall_doors_narrow",(-1138.5,794,0),90); M.prop("glazed_screen_118",(-1086,735,0)); M.prop("bin_blue",(-1150,-352,0))
    for i,e in list(M.ids.items()):                                             # the sixth tree planter, south of the yard
        if e.type=="CMapMesh" and abs(e["origin"][0]+1118)<8 and abs(e["origin"][1]+962)<14 and e["origin"][2]<30: M.paint(i,"woodchip",80,old="dirt"); M.paint(i,"concrete_agg",128,old="plaster")
