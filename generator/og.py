from PIL import Image, ImageDraw, ImageFont
import cairosvg, io
from pathlib import Path
G=Path(__file__).parent; OUT=G.parent/"site"/"img"
W,H=1200,630
im=Image.new("RGB",(W,H),"#05070A"); d=ImageDraw.Draw(im)
for x in range(0,W,4): d.line([(x,0),(x,H)],fill=(14,17,21))
for y in range(20,H,26):
    for x in range(700,W,26): d.ellipse([x-2,y-2,x+2,y+2],fill=(22,26,31))
b=Image.open(io.BytesIO(cairosvg.svg2png(url=str(G.parent/"brand/badge.svg"),output_width=430))).convert("RGBA")
im.paste(b,(740,(H-b.height)//2),b)
F=lambda n,s:ImageFont.truetype(str(G/"fonts"/n),s)
d.text((64,110),"JACKSONVILLE, FL · OPEN 24/7",font=F("JBMono-700.ttf",24),fill="#F2003C")
y=160
for t,c in [("The workshop","#ffffff"),("that comes","#ffffff"),("to you.","#F2003C")]:
    d.text((60,y),t,font=F("ArchivoExp-900.ttf",64),fill=c); y+=78
d.text((64,450),"Mobile auto repair · 4.8 on Google",font=F("Inter-600.ttf",28),fill="#C9CCD0")
d.text((64,500),"(904) 621-7077",font=F("Montserrat-900.ttf",44),fill="#ffffff")
for x in range(0,W,28): d.polygon([(x,H-12),(x+14,H-12),(x+28,H),(x+14,H)],fill="#F2003C")
im.save(OUT/"og.png"); print("og ok")
