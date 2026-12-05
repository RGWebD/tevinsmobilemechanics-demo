"""Vector redraw of the Tevin's Mobile Mechanics badge (faithful to their mark).
Coordinates measured on the 909x518 original. Text via fontTools glyph paths (Montserrat)."""
from pathlib import Path
import math, cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image

G = Path(__file__).resolve().parent; ROOT = G.parent
BRAND = ROOT / "brand"; BRAND.mkdir(exist_ok=True)
SITE = ROOT / "site"; IMG = SITE / "img"; IMG.mkdir(parents=True, exist_ok=True)
F = G / "fonts"
F7 = TTFont(F / "Montserrat-800.ttf"); F9 = TTFont(F / "Montserrat-900.ttf")
RED = "#F2003C"; INK = "#05070A"; WHITE = "#FFFFFF"; GREY = "#8C9096"; LGREY = "#C9CCD0"

def text_path(font, text, x0, y0, x1, y1):
    """Glyph outlines fitted into box (x0,y0)-(x1,y1) (cap box)."""
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); hm = font["hmtx"]
    upm = font["head"].unitsPerEm; x = 0; cmds = []; bp = BoundsPen(gs)
    for ch in text:
        g = cmap.get(ord(ch))
        if not g: continue
        pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0))); cmds.append(pen.getCommands())
        gs[g].draw(TransformPen(bp, (1, 0, 0, -1, x, 0)))
        x += hm[g][0]
    bx0, by0, bx1, by1 = bp.bounds
    sx = (x1 - x0) / (bx1 - bx0); sy = (y1 - y0) / (by1 - by0)
    tf = f"translate({x0} {y0}) scale({sx:.5f} {sy:.5f}) translate({-bx0:.1f} {-by0:.1f})"
    return f'<path transform="{tf}" d="{" ".join(cmds)}"/>'

def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.42
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'

def gear(cx, cy, r, teeth=20, fill=GREY):
    pts = []
    n = teeth * 4
    for i in range(n):
        a = 2 * math.pi * i / n; k = i % 4
        rr = r if k in (1, 2) else r - 9
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'

def emblem_art(c):
    """The red panel art (gear+wrench, van, ball, wheel). c = palette dict."""
    R, K, W, Gy, Lg = c["red"], c["ink"], c["white"], c["grey"], c["lgrey"]
    s = []
    # gear + wrench
    s.append(f'<circle cx="174" cy="162" r="84" fill="{K}"/>')
    s.append(gear(174, 162, 76, 20, Gy).replace(GREY, Gy).replace(INK, K))
    s.append(f'<circle cx="174" cy="162" r="60" fill="{Lg}"/><circle cx="174" cy="162" r="54" fill="{K}"/>')
    s.append(f'<circle cx="174" cy="162" r="49" fill="none" stroke="{W}" stroke-width="8"/>')
    s.append(f'<circle cx="174" cy="162" r="34" fill="{R}"/>')
    # wrench: black outline band then white
    s.append(f'<g transform="rotate(-36 236 145)">'
             f'<rect x="128" y="127" width="172" height="36" rx="8" fill="{K}"/>'
             f'<circle cx="312" cy="145" r="40" fill="{K}"/>'
             f'<rect x="134" y="134" width="164" height="22" rx="4" fill="{W}"/>'
             f'<rect x="134" y="148" width="164" height="8" rx="2" fill="{Gy}"/>'
             f'<circle cx="314" cy="145" r="30" fill="{W}"/>'
             f'<rect x="318" y="131" width="40" height="28" fill="{K}"/>'
             f'<rect x="322" y="136" width="40" height="18" fill="{R}"/>'
             f'<path d="M290 160 a30 30 0 0 0 40 8" fill="none" stroke="{Gy}" stroke-width="5"/>'
             f'</g>')
    # van (black silhouette with white accents)
    s.append(f'<path d="M262 226 L268 182 Q272 168 290 164 L340 156 L392 104 Q400 92 414 90 L606 80 Q620 80 620 94 L622 222 Q622 232 612 232 L280 234 Q262 234 262 226 Z" fill="{K}" stroke="{K}" stroke-width="14" stroke-linejoin="round"/>')
    s.append(f'<path d="M262 226 L268 182 Q272 168 290 164 L340 156 L392 104 Q400 92 414 90 L606 80 Q620 80 620 94 L622 222 Q622 232 612 232 L280 234 Q262 234 262 226 Z" fill="{K}"/>')
    # windows / highlights
    s.append(f'<path d="M350 154 L398 108 L422 105 L416 150 Z" fill="{K}" stroke="{W}" stroke-width="5" stroke-linejoin="round"/>')
    s.append(f'<path d="M372 146 L400 120" stroke="{Lg}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path d="M272 190 Q300 184 344 182" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path d="M414 98 L604 90" stroke="{W}" stroke-width="5" stroke-linecap="round"/>')
    s.append(f'<path d="M500 96 L500 146 L606 152" fill="none" stroke="{W}" stroke-width="4"/>')
    s.append(f'<path d="M290 178 L602 168" stroke="{W}" stroke-width="3.5" stroke-linecap="round"/>')
    s.append(f'<path d="M276 204 L340 200" stroke="{W}" stroke-width="4" stroke-linecap="round"/><path d="M280 214 L330 212" stroke="{Gy}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path d="M296 172 L330 170 L326 186 L292 188 Z" fill="none" stroke="{W}" stroke-width="3.5" stroke-linejoin="round"/><rect x="302" y="176" width="16" height="6" fill="{Lg}"/>')
    s.append(f'<path d="M606 104 L608 220" stroke="{W}" stroke-width="3.5"/>')
    for i in range(10):
        x = 532 + i * 7.6
        s.append(f'<path d="M{x:.1f} 110 L{x+1.5:.1f} 136" stroke="{R}" stroke-width="3.6" stroke-linecap="round"/>')
    s.append(f'<path d="M530 140 L604 144" stroke="{R}" stroke-width="3" stroke-linecap="round"/>')
    for wx in (420, 584):
        s.append(f'<circle cx="{wx}" cy="226" r="30" fill="{K}"/><circle cx="{wx}" cy="226" r="20" fill="{K}" stroke="{W}" stroke-width="2"/>'
                 f'<circle cx="{wx}" cy="224" r="11" fill="{W}"/><circle cx="{wx+3}" cy="227" r="6" fill="{Lg}"/>')
        s.append(f'<path d="M{wx-34} 214 A36 36 0 0 1 {wx+34} 214" fill="none" stroke="{W}" stroke-width="2.4"/>')
    # ball
    s.append(f'<circle cx="646" cy="86" r="24" fill="{K}"/><circle cx="648" cy="88" r="15" fill="{Gy}"/><circle cx="645" cy="84" r="14" fill="{W}"/>')
    # wheel / rotor
    s.append(f'<circle cx="734" cy="164" r="84" fill="{K}"/>')
    s.append(f'<path d="M672 136 A68 68 0 0 1 796 136" fill="none" stroke="{W}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<path d="M668 150 A68 68 0 0 1 800 150" fill="none" stroke="{Gy}" stroke-width="4" stroke-linecap="round" opacity=".9"/>')
    s.append(f'<path d="M682 210 A66 66 0 0 0 786 210" fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round"/>')
    s.append(f'<path d="M674 196 A70 70 0 0 0 794 196" fill="none" stroke="{Gy}" stroke-width="3.5" stroke-linecap="round"/>')
    s.append(f'<circle cx="734" cy="164" r="38" fill="{K}" stroke="{W}" stroke-width="5"/>')
    s.append(f'<circle cx="734" cy="164" r="30" fill="{R}"/><circle cx="734" cy="164" r="19" fill="{K}"/><circle cx="734" cy="164" r="9" fill="{W}"/>')
    return "".join(s)

PAL = {"red": RED, "ink": INK, "white": WHITE, "grey": GREY, "lgrey": LGREY}
MONO_W = {"red": "#FFFFFF", "ink": "none", "white": "#FFFFFF", "grey": "#FFFFFF", "lgrey": "#FFFFFF"}

def badge(mode="color"):
    """Full badge, viewBox 910x520."""
    if mode == "mono-dark":
        return badge("color").replace(RED, INK).replace(GREY, "#55585d").replace(LGREY, "#9a9da2")
    c = PAL
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 910 520">']
    s.append(f'<rect x="38" y="30" width="834" height="462" rx="98" fill="{INK}"/>')
    s.append(f'<rect x="54" y="46" width="802" height="430" rx="84" fill="none" stroke="{WHITE}" stroke-width="5"/>')
    s.append(f'<clipPath id="tp"><path d="M76 120 Q76 62 134 62 L776 62 Q834 62 834 120 L834 244 L76 244 Z"/></clipPath>')
    s.append(f'<path d="M76 120 Q76 62 134 62 L776 62 Q834 62 834 120 L834 244 L76 244 Z" fill="{RED}"/>')
    s.append(f'<g clip-path="url(#tp)">{emblem_art(c)}<rect x="60" y="238" width="800" height="12" fill="{INK}"/></g>')
    s.append(f'<rect x="78" y="256" width="754" height="76" fill="{WHITE}"/>')
    s.append(star(113, 296, 19, RED) + star(797, 296, 19, RED))
    s.append(f'<g fill="{INK}">{text_path(F7, "TEVIN’S MOBILE", 160, 272, 750, 318)}</g>')
    s.append(f'<g fill="{WHITE}">{text_path(F9, "MECHANICS", 104, 360, 812, 440)}</g>')
    s.append('</svg>')
    out = "".join(s)
    if mode == "mono-white":
        out = out.replace(f'fill="{INK}"', 'fill="none"', 1)
    return out

def emblem(size=512):
    """Square favicon/app emblem: van-on-red roundel with gear+wheel cropped art simplified."""
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">',
         f'<rect x="8" y="8" width="496" height="496" rx="110" fill="{INK}"/>',
         f'<rect x="30" y="30" width="452" height="452" rx="92" fill="none" stroke="{WHITE}" stroke-width="10"/>',
         f'<rect x="56" y="56" width="400" height="300" rx="70" fill="{RED}"/>',
         f'<g transform="translate(258 214) scale(1.12) translate(-441 -162)">{van_only()}</g>',
         f'<rect x="56" y="300" width="400" height="16" fill="{INK}"/>',
         f'<rect x="70" y="372" width="372" height="74" rx="14" fill="{WHITE}"/>',
         star(130, 409, 24, RED), star(256, 409, 24, RED), star(382, 409, 24, RED), '</svg>']
    return "".join(s)

def van_only():
    full = emblem_art(PAL)
    i = full.index('<path d="M262 226'); j = full.index('<circle cx="646"')
    return full[i:j]

def mark():
    """Badge top only (art panel), viewBox 910x290."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="30 22 850 262">'
            f'<rect x="38" y="30" width="834" height="246" rx="80" fill="{INK}"/>'
            f'<rect x="54" y="46" width="802" height="214" rx="66" fill="none" stroke="{WHITE}" stroke-width="5"/>'
            f'<clipPath id="mp"><rect x="76" y="62" width="758" height="182" rx="52"/></clipPath>'
            f'<rect x="76" y="62" width="758" height="182" rx="52" fill="{RED}"/>'
            f'<g clip-path="url(#mp)">{emblem_art(PAL)}<rect x="60" y="238" width="800" height="12" fill="{INK}"/></g></svg>')

def horizontal(light=False):
    """Badge mark (emblem art panel) + wordmark to the right, viewBox 1500x420."""
    m = mark().split(">", 1)[1].rsplit("</svg>", 1)[0]
    top = INK if light else WHITE
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 260">',
         f'<svg x="0" y="10" width="780" height="240" viewBox="30 22 850 262">{m}</svg>'.replace('id="mp"', 'id="mph"').replace('url(#mp)', 'url(#mph)'),
         f'<g fill="{top}">{text_path(F7, "TEVIN’S MOBILE", 810, 58, 1262, 106)}</g>',
         f'<g fill="{RED}">{text_path(F9, "MECHANICS", 810, 132, 1270, 210)}</g>', '</svg>']
    return "".join(s)

def badge_inner():
    b = badge("color"); return b.split(">", 1)[1].rsplit("</svg>", 1)[0]

def to_png(svg, path, w):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(path), output_width=w)

if __name__ == "__main__":
    B = badge("color"); (BRAND / "badge.svg").write_text(B); (IMG / "badge.svg").write_text(B)
    to_png(B, BRAND / "badge.png", 1820); to_png(B, IMG / "badge-900.png", 900)
    (BRAND / "badge-mono-dark.svg").write_text(badge("mono-dark")); to_png(badge("mono-dark"), BRAND / "badge-mono-dark.png", 910)
    E = emblem(); (BRAND / "emblem.svg").write_text(E); (SITE / "favicon.svg").write_text(E)
    for sz in (16, 32, 48, 180, 512): to_png(E, BRAND / f"favicon-{sz}.png", sz)
    Image.open(BRAND / "favicon-180.png").save(SITE / "apple-touch-icon.png")
    Image.open(BRAND / "favicon-32.png").save(SITE / "favicon-32.png")
    Image.open(BRAND / "favicon-512.png").save(SITE / "icon-512.png")
    Image.open(BRAND / "favicon-512.png").save(SITE / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    H = horizontal(); (BRAND / "lockup-horizontal.svg").write_text(H); (IMG / "lockup-horizontal.svg").write_text(H); to_png(H, BRAND / "lockup-horizontal.png", 1280)
    HL = horizontal(True); (BRAND / "lockup-horizontal-light.svg").write_text(HL); to_png(HL, BRAND / "lockup-horizontal-light.png", 1280)
    M = mark(); (BRAND / "mark.svg").write_text(M); (IMG / "mark.svg").write_text(M); to_png(M, BRAND / "mark.png", 1200)
    MW = badge("color").replace(RED, "#FFFFFF").replace(GREY, "#FFFFFF").replace(LGREY, "#FFFFFF")
    (BRAND / "badge-one-color-red.svg").write_text(badge("color").replace(GREY, RED).replace(LGREY, RED).replace(f'fill="{WHITE}"', f'fill="{RED}"').replace(f'stroke="{WHITE}"', f'stroke="{RED}"'))
    to_png((BRAND / "badge-one-color-red.svg").read_text(), BRAND / "badge-one-color-red.png", 910)
    print("ok")
