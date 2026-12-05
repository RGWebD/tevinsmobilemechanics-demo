from PIL import Image, ImageDraw, ImageFont
import cairosvg, io
from pathlib import Path
G=Path(__file__).parent; B=G.parent/"brand"
F=lambda n,s:ImageFont.truetype(str(G/"fonts"/n),s)
def svg(p,w): return Image.open(io.BytesIO(cairosvg.svg2png(url=str(B/p),output_width=w))).convert("RGBA")
W,H=2400,1900
im=Image.new("RGB",(W,H),"#0b0d10"); d=ImageDraw.Draw(im)
d.text((80,60),"TEVIN'S MOBILE MECHANICS — BRAND SHEET",font=F("Montserrat-900.ttf",54),fill="white")
d.text((80,130),"Redrawn as clean vector from the original badge · RGWebD 2026",font=F("Inter-400.ttf",28),fill="#8C9096")
def panel(x,y,w,h,bg,label,lc="#8C9096"):
    d.rounded_rectangle([x,y,x+w,y+h],28,fill=bg); d.text((x+24,y+h-46),label,font=F("JBMono-500.ttf",22),fill=lc)
# primary
panel(80,200,1000,640,"#15191e","PRIMARY BADGE · FULL COLOR"); b=svg("badge.svg",860); im.paste(b,(150,240),b)
panel(1120,200,1200,300,"#F5F4EF","HORIZONTAL · LIGHT","#5b6068"); h=svg("lockup-horizontal-light.svg",1100); im.paste(h,(1170,230),h)
panel(1120,540,1200,300,"#05070A","HORIZONTAL · DARK"); h=svg("lockup-horizontal.svg",1100); im.paste(h,(1170,570),h)
panel(80,880,560,420,"#F5F4EF","ONE COLOR · INK","#5b6068"); m=svg("badge-mono-dark.svg",480)
px=m.load()
for yy in range(m.height):
    for xx in range(m.width):
        r,g,bb,a=px[xx,yy]
        if a: px[xx,yy]=(5,7,10,a) if (r+g+bb)<600 else (245,244,239,a)
im.paste(m,(120,920),m)
panel(680,880,560,420,"#05070A","ONE COLOR · REVERSED"); m2=svg("badge-mono-dark.svg",480); im.paste(m2,(720,920),m2)
panel(1280,880,520,420,"#15191e","ONE COLOR · RED"); m3=svg("badge-one-color-red.svg",440); im.paste(m3,(1320,930),m3)
panel(1840,880,480,420,"#15191e","MARK / STACKED ART"); mk=svg("mark.svg",420); im.paste(mk,(1870,960),mk)
# icons
panel(80,1340,900,480,"#15191e","APP ICON & FAVICONS · 512 / 180 / 48 / 32 / 16")
x=120
for s in [300,180,48,32,16]:
    e=svg("emblem.svg",s); im.paste(e,(x,1380+(300-s)//2),e); x+=s+40
# palette
panel(1020,1340,1300,480,"#15191e","PALETTE · TYPE")
cols=[("#F2003C","Badge Red"),("#05070A","Ink"),("#FFFFFF","White"),("#8C9096","Tool Steel"),("#C9CCD0","Light Steel"),("#F5F4EF","Shop Paper")]
for i,(c,n) in enumerate(cols):
    x=1060+i*205; d.rounded_rectangle([x,1380,x+180,1520],18,fill=c,outline="#2a2f36",width=2)
    d.text((x,1530),n,font=F("Inter-600.ttf",22),fill="white"); d.text((x,1560),c,font=F("JBMono-500.ttf",20),fill="#8C9096")
d.text((1060,1610),"Archivo Expanded 900 — headlines",font=F("ArchivoExp-900.ttf",34),fill="white")
d.text((1060,1665),"MONTSERRAT 900 — LOGO & LABELS",font=F("Montserrat-900.ttf",30),fill="#F2003C")
d.text((1060,1712),"Inter — body copy · JetBrains Mono — TAGS",font=F("Inter-400.ttf",28),fill="#C9CCD0")
im.save(B/"logo-sheet.png"); print("sheet ok")
