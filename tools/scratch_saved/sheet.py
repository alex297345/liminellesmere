import sys,os; from PIL import Image,ImageDraw,ImageFont
R="C:/Users/alex2/tf2-mapping/reference/walk/f/"; a,b,out,cols,w=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
L=[int(f[:-4]) for f in sorted(os.listdir(R)) if f.endswith(".jpg")]; L=[t for t in L if a<=t<=b]
f=ImageFont.truetype("arialbd.ttf",18); h=int(w*1.6); O=Image.new("RGB",(cols*(w+4),((len(L)-1)//cols+1)*(h+4))); d=ImageDraw.Draw(O)
for i,t in enumerate(L):
    m=Image.open(R+"%04d.jpg"%t); m=m.crop((0,0,m.width,int(m.width*1.6))).resize((w,h)); x,y=i%cols*(w+4),i//cols*(h+4); O.paste(m,(x,y)); d.text((x+4,y+3),f"{t//60}:{t%60:02d}",fill="yellow",font=f,stroke_width=2,stroke_fill="black")
O.save(out); print(len(L),O.size)
