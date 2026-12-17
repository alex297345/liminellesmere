from PIL import Image,ImageDraw
m=Image.open("C:/Users/alex2/tf2-mapping/reference/aerial/mosaic.png").convert("RGB")
I=lambda x,y:(1072-(x-437.5)/5.83,1371+(y-194)/5.83)
a=I(3900,0);b=I(1800,2150);c=m.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); k=3;c=c.resize((c.width*k,c.height*k),Image.LANCZOS).rotate(180);d=ImageDraw.Draw(c)
# after rotate: left = map x 1800, top = y 2150
for x in range(1800,3901,100):
    X=(x-1800)/5.83*k; d.line((X,0,X,c.height),fill=(255,255,0) if x%500==0 else (120,120,60)); d.text((X+1,1),str(x),fill="white")
for y in range(0,2151,100):
    Y=(2150-y)/5.83*k; d.line((0,Y,c.width,Y),fill=(255,255,0) if y%500==0 else (120,120,60)); d.text((1,Y+1),str(y),fill="white")
c.save("C:/Users/alex2/AppData/Local/Temp/claude/s/408202414069/scratchpad/aer.png");print(c.size)
