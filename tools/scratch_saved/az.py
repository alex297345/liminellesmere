import sys; from PIL import Image,ImageDraw
x0,x1,y0,y1,k,out,st=*map(int,sys.argv[1:6]),sys.argv[6],int(sys.argv[7])
m=Image.open("C:/Users/alex2/tf2-mapping/reference/aerial/mosaic.png").convert("RGB"); I=lambda x,y:(1072-(x-437.5)/5.83,1371+(y-194)/5.83)
a=I(x1,y0);b=I(x0,y1);c=m.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1])));c=c.resize((c.width*k,c.height*k),Image.LANCZOS).rotate(180);d=ImageDraw.Draw(c)
for x in range(x0-x0%st+st,x1,st): X=(x-x0)/5.83*k; d.line((X,0,X,c.height),fill=(255,255,0)); d.text((X+1,1),str(x),fill="white")
for y in range(y0-y0%st+st,y1,st): Y=(y1-y)/5.83*k; d.line((0,Y,c.width,Y),fill=(255,255,0)); d.text((1,Y+1),str(y),fill="white")
c.save(out); print(c.size)
