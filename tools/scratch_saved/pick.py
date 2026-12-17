import sys; from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1]; L=sys.argv[2:]; f=ImageFont.truetype("arialbd.ttf",22); w,h=390,624
O=Image.new("RGB",(len(L)*(w+4),h)); d=ImageDraw.Draw(O)
for i,s in enumerate(L):
    a,b=map(int,s.split(":")); m=Image.open("C:/Users/alex2/tf2-mapping/reference/walk/f/%04d.jpg"%(a*60+b)); m=m.crop((0,0,m.width,int(m.width*1.6))).resize((w,h),Image.LANCZOS); O.paste(m,(i*(w+4),0)); d.text((i*(w+4)+4,3),s,fill="yellow",font=f,stroke_width=2,stroke_fill="black")
O.save(out)
