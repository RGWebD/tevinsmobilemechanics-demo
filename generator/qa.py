#!/usr/bin/env python3
import asyncio, os, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8947/tevinsmobilemechanics-demo/"
if not BASE.endswith("/"):
    BASE += "/"
TAG = sys.argv[2] if len(sys.argv) > 2 else "r1"
OUT = "/workspace/tevins-demo/work/qa-" + TAG
os.makedirs(OUT, exist_ok=True)
PAGES = ["", "services/", "services/diagnostics/", "services/brakes/", "services/tune-ups/", "services/oil-change/", "services/radiator/", "services/ac-repair/", "services/fuel-pump/", "services/clutch-transmission/", "services/belts/", "services/pre-purchase-inspection/", "services/volkswagen/", "services/more-repairs/", "reviews/", "about/", "contact/", "inspection-agreement/", "404.html"]

# Our voice (not review cards / blockquotes / disclaimers quoting clients)
BAN = re.compile(r"\b(expert|specialist|certified|guarantee|licensed|insured|award)\b", re.I)

JS = r"""() => {
  const ov = document.documentElement.scrollWidth > window.innerWidth + 1;
  const wide = [...document.querySelectorAll('body *')].filter(el => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.right > innerWidth + 2 && s.position !== 'fixed' && s.overflow !== 'hidden'
      && !el.closest('.tape, .strip, .hero, .phero, .cta-band, .intro, .mbar, .nav, .torque, .ftr')
      && r.width > 0 && r.height > 0;
  }).slice(0, 6).map(el => (el.className||el.tagName||'').toString().slice(0,80));
  const broken = [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src') && i.getAttribute('src') !== '').map(i => i.getAttribute('src'));
  const srcs = [...document.querySelectorAll('img')].map(i => (i.getAttribute('src')||'')).filter(s => s.startsWith('img/') && !/emblem|badge|logo|lockup|og|mark/.test(s));
  const dup = srcs.filter((s,i) => srcs.indexOf(s) !== i);
  let ld = [];
  document.querySelectorAll('script[type="application/ld+json"]').forEach(s => {
    try { const j = JSON.parse(s.textContent); ld.push(j['@type'] || 'ok'); }
    catch(e){ ld.push('INVALID'); }
  });
  const cnt = [...document.querySelectorAll('[data-count]')].map(el => el.textContent.trim() + '/' + el.getAttribute('data-count'));
  const hidden = [...document.querySelectorAll('.reveal')].filter(el => !el.classList.contains('on')).length;
  const body = document.body.innerText || '';
  const placeholders = /\{[A-Z_]+\}/.test(body);
  // Our voice: headings, buttons, eyebrows — not blockquotes or .disclaimer
  const voice = [...document.querySelectorAll('h1,h2,h3,.eyebrow,.btn,nav,p,li')].filter(el=>!el.closest('blockquote,.ticket,.pull,.legal')).map(el => el.innerText).join(' ');
  return {ov, wide, broken, dup, ld, cnt, hidden, placeholders, voice, H: document.body.scrollHeight, W: document.documentElement.scrollWidth};
}"""

async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        issues = []
        for w, h in [(1440, 900), (390, 844)]:
            for pg_ in PAGES:
                ctx = await b.new_context(
                    viewport={"width": w, "height": h},
                    device_scale_factor=1 if w > 500 else 2,
                    is_mobile=w < 500,
                    has_touch=w < 500,
                )
                pg = await ctx.new_page()
                errs = []
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda err: errs.append(str(err)))
                wait = "domcontentloaded" if "github.io" in BASE else "load"
                await pg.goto(BASE + pg_, wait_until=wait, timeout=90000)
                intro = await pg.query_selector("#intro:not([hidden])")
                if intro:
                    await intro.click()
                    await pg.wait_for_timeout(250)
                await pg.wait_for_timeout(800)
                n = (pg_.replace(".html", "").strip('/').replace('/', '_') or 'index')
                await pg.screenshot(path=f"{OUT}/{n}-{w}-hero.png")
                H = await pg.evaluate("document.body.scrollHeight")
                y = 0
                while y < H:
                    y += 500
                    await pg.evaluate(f"window.scrollTo(0,{y})")
                    await pg.wait_for_timeout(80)
                    H = await pg.evaluate("document.body.scrollHeight")
                await pg.wait_for_timeout(1400)
                r = await pg.evaluate(JS)
                await pg.screenshot(path=f"{OUT}/{n}-{w}-full.png", full_page=True)
                if r.get("voice") and BAN.search(r["voice"]):
                    issues.append(f"{n} {w} BANNED-VOICE: {BAN.search(r['voice']).group(0)}")
                menu = ""
                if w < 500 and pg_ != "404.html":
                    burger = await pg.query_selector(".menu")
                    if burger:
                        await burger.click()
                        await pg.wait_for_timeout(200)
                        vis = await pg.evaluate("() => { const m=document.getElementById('nav'); return m && m.classList.contains('open'); }")
                        menu = "menu-ok" if vis else "MENU-FAIL"
                        await pg.screenshot(path=f"{OUT}/{n}-{w}-menu.png")
                if pg_ == "" and w == 390:
                    ctx2 = await b.new_context(
                        viewport={"width": w, "height": h},
                        device_scale_factor=2, is_mobile=True, has_touch=True,
                        reduced_motion="reduce",
                    )
                    p2 = await ctx2.new_page()
                    await p2.goto(BASE + pg_, wait_until="load", timeout=90000)
                    await p2.wait_for_timeout(400)
                    hid = await p2.evaluate("""() => [...document.querySelectorAll('.reveal')].filter(el => {
                      const s=getComputedStyle(el); return s.opacity==='0' || s.visibility==='hidden';
                    }).length""")
                    if hid:
                        issues.append(f"reduced-motion hidden elements: {hid}")
                    await p2.screenshot(path=f"{OUT}/index-390-reduced.png")
                    await ctx2.close()

                note = []
                if r["ov"]: note.append(f"OVERFLOW W={r['W']}")
                if r["wide"]: note.append("wide:"+str(r["wide"]))
                if r["broken"]: note.append("BROKEN:"+str(r["broken"]))
                if r["dup"]: note.append("DUP:"+str(r["dup"]))
                if "INVALID" in r["ld"]: note.append("BAD JSON-LD")
                if r["placeholders"]: note.append("PLACEHOLDER")
                if r["hidden"] and w == 1440: note.append(f"hidden-reveals:{r['hidden']}")
                if errs: note.append("console:"+"; ".join(errs)[:200])
                if menu: note.append(menu)
                line = f"{n:10} {w} H={r['H']} ld={r['ld']} cnt={r['cnt']} {' | '.join(note) or 'ok'}"
                print(line)
                if any(k in line for k in ("OVERFLOW","BROKEN","DUP","BAD JSON","PLACEHOLDER","MENU-FAIL")):
                    issues.append(line)
                await ctx.close()
        await b.close()
        print("ISSUES", len(issues))
        for i in issues:
            print(" -", i)
        from pathlib import Path
        Path(OUT, "summary.txt").write_text("\n".join(issues) or "ok\n")

if __name__ == "__main__":
    asyncio.run(run())
