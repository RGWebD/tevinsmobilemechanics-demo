import json, shutil, html, re
from pathlib import Path
from urllib.parse import quote
from data import *

G = Path(__file__).resolve().parent
OUT = G.parent / "site"
VER = "1"
E = html.escape
REPO = "/tevinsmobilemechanics-demo/"

ICONS = {
 "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 "sms": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "check": '<path d="M4 12l5 5L20 6"/>',
 "home": '<path d="M3 11l9-7 9 7v10h-6v-6H9v6H3z"/>',
 "van": '<path d="M2 16V8a2 2 0 0 1 2-2h11l5 5v5z"/><path d="M15 6v5h5M7 11h4"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
 "wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.1L3 17.7 6.3 21l6.3-6.3a4 4 0 0 0 5.1-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
 "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
 "warn": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
 "star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
}
def icon(k, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[k]}</svg>'

def stars(val=4.8, cls="stars"):
    pct = float(val) / 5 * 100
    one = '<path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/>'
    row = "".join(f'<svg viewBox="0 0 24 24" aria-hidden="true">{one}</svg>' for _ in range(5))
    return f'<span class="{cls}" role="img" aria-label="Rated {val} out of 5 on Google"><span class="st-bg">{row}</span><span class="st-fg" style="width:{pct:.0f}%">{row}</span></span>'

def r_(d): return "../" * d
def svc_url(ref, d):
    slug, _, anc = ref.partition("#")
    return f'{r_(d)}services/{slug}/' + (f'#{anc}' if anc else '')
def svc_name(ref):
    slug, _, anc = ref.partition("#")
    if anc:
        return next(m[1] for m in MORE if m[0] == anc)
    return SVC[slug]["name"]

SMS_HELLO = SMS + "?&body=" + quote("Hi Tevin, I need a mobile mechanic. My car is at: ")

BIZ_ID = BASE + "#business"
def biz(full=False):
    b = {"@context": "https://schema.org", "@type": "AutoRepair", "@id": BIZ_ID, "name": NAME, "url": BASE, "telephone": "+1-904-621-7077",
         "image": BASE + "img/photos/curbside-brake-job.webp", "logo": BASE + "img/badge-900.png",
         "areaServed": [{"@type": "City", "name": "Jacksonville", "containedInPlace": {"@type": "State", "name": "Florida"}}, {"@type": "Place", "name": "Orange Park, FL"}, {"@type": "Place", "name": "Jacksonville Beaches, FL"}],
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59"}],
         "aggregateRating": {"@type": "AggregateRating", "ratingValue": RATING, "reviewCount": COUNT, "bestRating": "5"},
         "priceRange": "Free estimates", "sameAs": [GMAPS],
         "slogan": "The workshop that comes to you"}
    if full:
        b["review"] = [{"@type": "Review", "author": {"@type": "Person", "name": r["name"]}, "reviewBody": r["text"], "publisher": {"@type": "Organization", "name": "Google"}} for r in REVIEWS[:6]]
        b["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Mobile auto repair", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": BASE + f"services/{s['slug']}/"}} for s in SERVICES]}
    return b

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}
def faqld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

NAV = [("Services", "services/"), ("Inspections", "services/pre-purchase-inspection/"), ("Reviews", "reviews/"), ("About", "about/"), ("Contact", "contact/")]

def head(title, desc, path, d, schema=(), cls=""):
    r = r_(d); url = BASE + path
    sch = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta name="theme-color" content="#05070A"><meta property="og:type" content="website"><meta property="og:site_name" content="{E(NAME)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}img/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml"><link rel="icon" href="{r}favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preload" href="{r}fonts/ArchivoExp-900.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fonts/Inter-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}styles.css?v={VER}">{sch}</head><body class="{cls}">
<a class="skip" href="#main">Skip to content</a>'''

def header(d, cur=""):
    r = r_(d)
    links = "".join(f'<a href="{r}{u}"{" aria-current=page" if cur == u else ""}>{n}</a>' for n, u in NAV)
    return f'''<header class="hdr" id="top"><div class="hdr-in">
<a class="brand" href="{r or './'}" aria-label="{E(NAME)} home"><img src="{r}img/badge.svg" alt="" width="84" height="48"><span class="brand-t"><b>Tevin's Mobile</b><i>Mechanics</i></span></a>
<nav class="nav" id="nav" aria-label="Main">{links}<a class="nav-call" href="tel:{TEL}">{icon("phone")} {PHONE}</a></nav>
<span class="open247" title="Open 24 hours, 7 days"><i></i>Open 24/7</span>
<a class="btn btn-red hdr-call" href="tel:{TEL}">{icon("phone")}<span>{PHONE}</span></a>
<button class="menu" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
</div></header>
<div class="torque" aria-hidden="true"><div class="tq-scale"></div><div class="tq-needle"><span>0</span></div><b>FT·LB</b></div>'''

def marquee():
    items = ["Open 24 hours, 7 days", "We come to you", "Upfront pricing, no hidden fees", "Free estimates", "Cars · SUVs · Trucks · Diesel · RVs", "Home · Work · Roadside", f"{RATING} on Google · {COUNT} reviews"]
    seq = "".join(f'<span>{E(t)}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>' for t in items)
    return f'<div class="tape" role="region" aria-label="Highlights"><div class="tape-in"><div class="tape-row">{seq}</div><div class="tape-row" aria-hidden="true">{seq}</div></div></div>'

def cta_band(d, title="Stuck right now?", sub="Call or text with your location. Open 24 hours, every day of the week."):
    return f'''<section class="cta-band"><div class="wrap"><div class="cta-badge reveal">
<div class="cta-red"><p class="eyebrow mono">Jacksonville · Open 24/7</p><h2>{title}</h2><p>{sub}</p>
<div class="cta-btns"><a class="btn btn-ink" href="tel:{TEL}">{icon("phone")} Call {PHONE}</a><a class="btn btn-ghost-w" href="{SMS_HELLO}">{icon("sms")} Text your location</a></div></div>
<div class="cta-band-w"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg><span>The workshop that comes to you</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg></div>
</div></div></section>'''

def footer(d):
    r = r_(d)
    sv = "".join(f'<li><a href="{r}services/{s["slug"]}/">{E(s["name"])}</a></li>' for s in SERVICES)
    return f'''<footer class="ftr"><div class="wrap ftr-grid">
<div class="ftr-brand"><button class="horn" type="button" aria-label="Honk the horn"><img src="{r}img/badge.svg" alt="{E(NAME)} badge" width="210" height="120"></button>
<p>Mobile auto repair across Jacksonville and the surrounding communities. We bring the workshop to your home, your job, or the side of the road.</p>
<div class="ftr-van" aria-hidden="true"><svg viewBox="0 0 120 50"><path d="M6 40V18q0-6 6-8l14-6h82q6 0 6 6v30z" fill="#F2003C"/><path d="M14 20l14-10h10v12H14z" fill="#05070A"/><circle cx="28" cy="42" r="7" fill="#05070A"/><circle cx="96" cy="42" r="7" fill="#05070A"/></svg></div></div>
<div><h3>Call or text</h3><p><a class="ftr-ph" href="tel:{TEL}">{PHONE}</a></p><p class="mono">OPEN 24 HOURS · 7 DAYS</p><p>Jacksonville, FL &amp; surrounding areas</p>
<p class="ftr-g"><a href="{GMAPS}" rel="noopener" target="_blank">{stars()} <span>{RATING} · {COUNT} Google reviews</span></a></p></div>
<div><h3>Services</h3><ul>{sv}</ul></div>
<div><h3>Shop</h3><ul><li><a href="{r}services/">All services</a></li><li><a href="{r}reviews/">Reviews</a></li><li><a href="{r}about/">About</a></li><li><a href="{r}contact/">Contact</a></li><li><a href="{r}inspection-agreement/">Inspection agreement</a></li></ul></div>
</div><div class="wrap ftr-base"><span>© 2026 {E(NAME)}</span><span class="mono">JACKSONVILLE · FL · 24/7</span></div></footer>
<div class="mbar"><a href="tel:{TEL}">{icon("phone")} Call</a><a href="{SMS_HELLO}">{icon("sms")} Text</a></div>
<script src="{r}script.js?v={VER}" defer></script></body></html>'''

INTRO = '''<div class="intro" id="intro" hidden aria-hidden="true"><div class="intro-road"></div>
<svg class="intro-van" viewBox="0 0 420 190"><g><path d="M20 150V92q0-18 16-26l52-34q8-5 18-5h282q14 0 14 14v109z" fill="#0d1014" stroke="#fff" stroke-width="5"/><path d="M60 92l46-42h40v46H60z" fill="#C9CCD0"/><rect x="170" y="40" width="130" height="100" rx="6" fill="#121519" stroke="#8C9096" stroke-width="3"/><rect class="intro-door" x="170" y="40" width="130" height="100" rx="6" fill="#F2003C"/><rect x="20" y="124" width="382" height="14" fill="#F2003C"/><circle cx="96" cy="156" r="24" fill="#05070A" stroke="#fff" stroke-width="5"/><circle cx="330" cy="156" r="24" fill="#05070A" stroke="#fff" stroke-width="5"/><circle cx="96" cy="156" r="8" fill="#C9CCD0"/><circle cx="330" cy="156" r="8" fill="#C9CCD0"/></g></svg>
<img class="intro-badge" src="img/badge.svg" alt="" width="300" height="171"><button class="intro-skip" type="button">Skip</button></div>'''

HERO_JOBS = [("curbside-brake-job", "Brake job · curbside", "Wheel off, jack down, right at the curb.", "A white sedan on a jack at the curb with its front wheel off during a mobile brake job"),
             ("under-the-hood", "Diagnosis · driveway", "Working the problem where the car sits.", "A mechanic in a hi-vis vest working under the hood of a car"),
             ("driveway-ranger", "Repair · home driveway", "Hood up in the driveway, no tow truck.", "A green pickup truck with its hood up in a residential driveway"),
             ("roadside-brake-job", "Brakes · roadside", "Parts and tools laid out beside the car.", "A brake job in progress beside a car with the wheel off and tools on the pavement")]

def hero_home():
    slides = "".join(f'<figure class="bay-slide{" on" if i == 0 else ""}" data-i="{i}"><img src="img/photos/{p}.webp" alt="{E(alt)}" {"fetchpriority=high" if i == 0 else "loading=lazy"} width="1100" height="1100"></figure>' for i, (p, t, c, alt) in enumerate(HERO_JOBS))
    tags = json.dumps([[t, c] for _, t, c, _ in HERO_JOBS])
    dots = "".join(f'<button type="button" class="bay-dot{" on" if i == 0 else ""}" aria-label="Job {i+1}: {E(t)}" data-i="{i}"></button>' for i, (_, t, _, _) in enumerate(HERO_JOBS))
    return f'''<section class="hero"><div class="hero-steel"></div><div class="wrap hero-grid">
<div class="hero-copy">
<p class="eyebrow mono"><span class="dot"></span>Jacksonville, FL · Open 24/7</p>
<h1><span class="h1a">The workshop</span> <span class="h1b">that comes</span> <span class="h1c">to you.</span></h1>
<p class="lede">Brakes, starters, alternators, diagnostics, A/C and more, fixed in your driveway, your work parking lot, or the side of the road. Upfront pricing, free estimates, no tow truck.</p>
<div class="hero-btns"><a class="btn btn-red btn-lg" href="tel:{TEL}">{icon("phone")} Call {PHONE}</a><a class="btn btn-ghost btn-lg" href="{SMS_HELLO}">{icon("sms")} Text your location</a></div>
<a class="hero-rating" href="reviews/">{stars()}<span><b>{RATING}</b> on Google · {COUNT} reviews</span></a>
</div>
<div class="van-side" data-tags='{E(tags)}'>
<div class="van-cab" aria-hidden="true"><span class="cab-win"></span><span class="cab-mirror"></span><span class="cab-handle"></span><span class="cab-light"></span></div>
<div class="van-cargo"><div class="van-roof"><span class="rail"></span></div>
<div class="bay" aria-live="polite">
{slides}
<div class="door" aria-hidden="true"><span class="door-win"></span><span class="door-handle"></span><span class="door-stripe"></span><span class="door-plate"><img src="img/badge.svg" alt="" width="140" height="80"></span></div>
<div class="bay-tag"><b class="mono">JOB <span class="bt-n">01</span></b><span class="bt-t">{E(HERO_JOBS[0][1])}</span><i class="bt-c">{E(HERO_JOBS[0][2])}</i></div>
</div></div>
<div class="van-sill"><span>TEVIN'S MOBILE MECHANICS</span><span class="mono">{PHONE}</span></div>
<div class="bay-ctl"><button type="button" class="bay-btn" data-act="prev" aria-label="Previous job">‹</button>{dots}<button type="button" class="bay-btn" data-act="next" aria-label="Next job">›</button><button type="button" class="bay-btn bay-pause" aria-label="Pause slideshow" aria-pressed="false">❚❚</button></div>
</div></div></section>'''

def sockets():
    S = [("4.8", "4.8", "Google rating"), ("288", "288", "Google reviews"), ("24/7", None, "Open every day"), ("FREE", None, "Estimates")]
    out = "".join(f'<div class="socket reveal"><div class="sk"><div class="sk-hex"><b{f" data-count={c}" if c else ""}>{v}</b></div></div><span class="sk-size mono">{["3/8","1/2","3/4","1"][i]} IN</span><p>{l}</p></div>' for i, (v, c, l) in enumerate(S))
    return f'<section class="rail-sec" aria-label="At a glance"><div class="wrap"><div class="rail"><div class="rail-bar"></div>{out}</div></div></section>'

def how():
    steps = [("Call or text", "Tell us where the car is and what it's doing. Day or night, any day of the week."), ("We roll out", "A fully equipped mobile workshop heads to your home, job, or roadside spot."), ("Fixed where it sits", "You hear the price up front, then we do the work right there. No tow, no waiting room.")]
    cards = "".join(f'<li class="how-step reveal"><span class="how-n mono">STEP {i+1:02d}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    return f'''<section class="how"><div class="wrap"><div class="sec-head reveal"><p class="eyebrow mono">How it works</p><h2>No garage? No problem.</h2><p class="sr-plain">Three steps from a broken-down car to a fixed one, without leaving where you are.</p></div><ol class="how-row">{cards}</ol>
<div class="how-road" aria-hidden="true"><svg class="how-van" viewBox="0 0 120 50"><path d="M6 40V18q0-6 6-8l14-6h82q6 0 6 6v30z" fill="#F2003C"/><path d="M14 20l14-10h10v12H14z" fill="#05070A"/><circle cx="28" cy="42" r="7" fill="#05070A" stroke="#fff" stroke-width="2"/><circle cx="96" cy="42" r="7" fill="#05070A" stroke="#fff" stroke-width="2"/></svg></div></div></section>'''

def chest(d=0, intro=True):
    dr = ""
    for i, (n, title, hint, refs) in enumerate(DRAWERS):
        tray = "".join(f'<a class="foam" href="{svc_url(ref, d)}"><span class="foam-cut">{icon("wrench")}</span><span>{E(svc_name(ref))}</span>{icon("arrow","ico arr")}</a>' for ref in refs)
        dr += f'''<div class="drawer{" open" if i == 0 else ""}"><h3 class="dr-h"><button type="button" class="dr-pull" id="drb{i}" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="drt{i}"><span class="dr-n mono">{n}</span><span class="dr-t">{E(title)}</span><span class="dr-hint">{E(hint)}</span><span class="dr-bar" aria-hidden="true"></span></button></h3>
<div class="dr-tray" id="drt{i}" role="region" aria-labelledby="drb{i}"{"" if i == 0 else " hidden"}><div class="dr-foam">{tray}</div></div></div>'''
    head_ = f'''<div class="sec-head reveal"><p class="eyebrow mono">The tool chest</p><h2>Pull a drawer.</h2><p>Every repair we do on site, sorted the way a mechanic would sort it. Open a drawer to see what's inside.</p></div>''' if intro else ""
    return f'''<section class="chest-sec"><div class="wrap">{head_}
<div class="chest reveal"><div class="chest-top"><img src="{r_(d)}img/badge.svg" alt="" width="140" height="80"><span class="mono">ROLL-CAB · 6 DRAWERS</span><span class="chest-vent" aria-hidden="true"></span></div>
<div class="chest-body" data-chest>{dr}</div><div class="chest-feet" aria-hidden="true"><i></i><i></i></div></div>
<p class="kbd-hint mono">Use ↑ ↓ to move between drawers</p></div></section>'''

STRIP = [("alternator-tailgate", "ALTERNATOR · ON THE TAILGATE", "An alternator resting on a red truck tailgate"), ("knuckle-rotor", "STEERING KNUCKLE · ROTOR", "A steering knuckle and brake rotor exposed with the wheel removed"), ("drum-brake", "REAR DRUM BRAKE", "A rear drum brake assembly with the drum removed"), ("engine-bay-silver", "ENGINE BAY · ON SITE", "The open engine bay of a silver car parked outdoors"), ("axle-garage", "DRIVESHAFT · OUT", "A driveshaft lying on a garage floor"), ("malibu-hood-up", "HOOD UP · CURBSIDE", "A red sedan with its hood up at the curb"), ("truck-front-wheel", "F-250 · FRONT WHEEL OFF", "A white pickup truck on a jack with the front wheel off")]
def strip(d=0, skip=()):
    items = "".join(f'<figure class="shot"><img src="{r_(d)}img/photos/{p}.webp" alt="{E(a)}" loading="lazy" width="600" height="800"><figcaption class="mono">{t}</figcaption></figure>' for p, t, a in STRIP if p not in skip)
    return f'''<section class="strip-sec"><div class="wrap"><div class="sec-head reveal row"><div><p class="eyebrow mono">From the job</p><h2>Real driveways. Real repairs.</h2></div><p>Parts out, tools down, done on site around Jacksonville.</p></div></div><div class="strip" tabindex="0" aria-label="Job photos, scroll sideways">{items}</div></section>'''

def ticket(r, i):
    price = f'<span class="tk-price mono">{E(r["price"])}</span>' if r["price"] else ""
    return f'''<figure class="ticket reveal" style="--r:{[-2.2,1.6,-1,2.4,-1.8,1.1][i % 6]}deg"><span class="tk-hook" aria-hidden="true"></span><div class="tk-head mono"><span>{E(r["tag"])}</span><span>No. {i+1:03d}</span></div>
<blockquote>{E(r["text"])}</blockquote><figcaption><b>{E(r["name"])}</b><span class="mono">Google review</span>{price}</figcaption></figure>'''

def pegboard(n, d=0, more=True):
    t = "".join(ticket(r, i) for i, r in enumerate(REVIEWS[:n]))
    link = f'<div class="peg-more"><a class="btn btn-ghost" href="{r_(d)}reviews/">Read more reviews {icon("arrow")}</a><a class="btn btn-link" href="{GMAPS}" target="_blank" rel="noopener">See all {COUNT} on Google ↗</a></div>' if more else ""
    return f'''<section class="peg-sec"><div class="wrap"><div class="sec-head reveal"><p class="eyebrow mono">Job tickets</p><h2>Hung on the board.</h2>
<p class="peg-rate">{stars()} <span><b>{RATING}</b> from {COUNT} Google reviews</span></p></div><div class="peg">{t}</div>{link}</div></section>'''

def clipboard(d=0, full=False):
    rows = ""
    for i, (t, desc, pts) in enumerate(CHECKLIST):
        li = "".join(f"<li>{E(p)}</li>" for p in pts)
        rows += f'''<li class="cb-row"><label><input type="checkbox" class="cb-chk" value="{E(t)}"><span class="cb-box" aria-hidden="true">{icon("check")}</span><span class="cb-t"><b>{i+1:02d} · {E(t)}</b><span>{E(desc)}</span></span></label>{f'<ul class="cb-pts">{li}</ul>' if full else ''}</li>'''
    body = quote("Hi Tevin, I'd like a pre-purchase inspection. Car (year/make/model): \nWhere it's parked: ")
    return f'''<div class="clip reveal" data-clip><div class="clip-clip" aria-hidden="true"><span></span></div><div class="clip-paper">
<div class="clip-head"><span class="mono">PRE-PURCHASE INSPECTION</span><span class="mono clip-count" aria-live="polite">0 / 6 checked</span></div>
<p class="clip-intro">Tick through the six sections we cover at the seller's location. Each one comes back to you on paper with the mechanic's notes.</p>
<ol class="cb-list">{rows}</ol>
<div class="clip-foot"><div class="clip-meter" aria-hidden="true"><i></i></div><p class="mono">45–90 MIN · AT THE SELLER'S LOCATION</p>
<div class="clip-btns"><a class="btn btn-red" href="{SMS}?&body={body}">{icon("sms")} Text us the car</a><a class="btn btn-ghost-d" href="tel:{TEL}">{icon("phone")} Call</a></div></div></div></div>'''

def faq_block(faqs, title="Questions, answered", eyebrow="FAQ"):
    it = "".join(f'<details class="qa reveal"><summary><span>{E(q)}</span><i aria-hidden="true"></i></summary><p>{E(a)}</p></details>' for q, a in faqs)
    return f'<section class="faq-sec"><div class="wrap narrow"><div class="sec-head reveal"><p class="eyebrow mono">{eyebrow}</p><h2>{title}</h2></div>{it}</div></section>'

def write(path, html_):
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html_)

# ------------------------------------------------------------------ pages
def home():
    sch = [biz(True), faqld(HOME_FAQ)]
    h = head(f"{NAME} | 24/7 Mobile Mechanic in Jacksonville, FL", "Mobile mechanic in Jacksonville, FL, open 24 hours, 7 days. Brakes, diagnostics, starters, alternators, A/C, fuel pumps and pre-purchase inspections at your home, work or roadside. Call (904) 621-7077.", "", 0, sch, "home")
    h += INTRO + header(0) + '<main id="main">' + hero_home() + marquee() + sockets() + how() + chest(0)
    h += f'''<section class="insp-sec"><div class="wrap insp-grid"><div class="insp-copy reveal"><p class="eyebrow mono">Buying used?</p><h2>We'll meet you at the seller.</h2>
<p>A lot on Atlantic Boulevard, a driveway in Orange Park, a private seller at the Beaches. We come to wherever the car is parked and work through our written checklist while you're there. You get the checklist back with the mechanic's notes the same visit, while you can still negotiate or walk away.</p>
<a class="btn btn-link" href="services/pre-purchase-inspection/">What the inspection covers {icon("arrow")}</a></div>{clipboard(0)}</div></section>'''
    h += strip(0) + pegboard(6, 0) + faq_block(HOME_FAQ) + cta_band(0) + '</main>' + footer(0)
    write("index.html", h)

def services_hub():
    d = 1
    sch = [biz(), crumbs([("Home", ""), ("Services", "services/")])]
    cards = "".join(f'''<a class="svc-card reveal" href="{s["slug"]}/"><span class="svc-tag mono">{E(s["tag"])}</span><h3>{E(s["name"])}</h3><p>{E(s["short"])}</p><span class="svc-go">{icon("arrow")}</span></a>''' for s in SERVICES)
    h = head(f"Mobile Auto Repair Services in Jacksonville, FL | {NAME}", "Every repair Tevin's Mobile Mechanics does on site in Jacksonville: brakes, diagnostics, tune-ups, oil changes, radiators, A/C, fuel pumps, clutches, belts, inspections, VW repair and more.", "services/", d, sch)
    h += header(d, "services/") + f'''<main id="main"><section class="phero"><div class="hero-steel"></div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>Services</span></nav>
<p class="eyebrow mono">Services</p><h1>Everything in the van.</h1><p class="lede">If it can be fixed in a driveway, it's in here. Open a drawer or jump straight to a service page.</p>
<div class="hero-btns"><a class="btn btn-red" href="tel:{TEL}">{icon("phone")} Call {PHONE}</a><a class="btn btn-ghost" href="{SMS_HELLO}">{icon("sms")} Text your location</a></div></div></section>'''
    h += chest(d, intro=False) + f'<section class="svc-grid-sec"><div class="wrap"><div class="sec-head reveal"><p class="eyebrow mono">Service pages</p><h2>Pick the job.</h2></div><div class="svc-grid">{cards}</div></div></section>' + cta_band(d) + "</main>" + footer(d)
    write("services/index.html", h)

def related(s, d):
    group = next((g for g in DRAWERS if s["slug"] in [x.split("#")[0] for x in g[3]]), DRAWERS[0])
    refs = [x for x in group[3] if x.split("#")[0] != s["slug"]]
    pool = refs + [x.slug if False else x for x in ["diagnostics", "brakes", "pre-purchase-inspection", "more-repairs#alternator"] if x.split("#")[0] != s["slug"] and x not in refs]
    return "".join(f'<a class="rel" href="{svc_url(x, d)}"><span>{E(svc_name(x))}</span>{icon("arrow")}</a>' for x in pool[:4])

def service(s):
    d = 2; slug = s["slug"]
    faqs = s.get("faqs") or []
    sch = [biz(), {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": s["name"], "provider": {"@id": BIZ_ID}, "areaServed": {"@type": "City", "name": "Jacksonville"}, "description": s["short"], "url": BASE + f"services/{slug}/"},
           crumbs([("Home", ""), ("Services", "services/"), (s["name"], f"services/{slug}/")])]
    if faqs: sch.append(faqld(faqs))
    title = f'{s["name"]} in Jacksonville, FL | Mobile | {NAME}'
    h = head(title, f'{s["short"]} Mobile {s["name"].lower()} in Jacksonville, FL, open 24/7. Call (904) 621-7077.', f"services/{slug}/", d, sch, "svc")
    img = f'<figure class="phero-photo"><img src="../../img/photos/{s["photo"]}.webp" alt="{E(s["name"])} on site in Jacksonville" width="900" height="1100" fetchpriority="high"><figcaption class="mono">{E(s["tag"])} · ON SITE</figcaption></figure>'
    timechip = f'<div class="timechip">{icon("clock")}<span><b>{E(s["time"][0])}</b>{E(s["time"][1])}</span></div>' if s.get("time") else ""
    h += header(d, "services/pre-purchase-inspection/" if slug == "pre-purchase-inspection" else "services/") + f'''<main id="main"><section class="phero has-photo"><div class="hero-steel"></div><div class="wrap phero-grid"><div>
<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Home</a><span>/</span><a href="../">Services</a><span>/</span><span>{E(s["name"])}</span></nav>
<p class="eyebrow mono">{E(s["tag"])} · Mobile · Jacksonville</p><h1>{E(s["h1"])}</h1><span class="sr-plain">{E(s["name"])} in Jacksonville, FL</span><p class="lede">{E(s["lede"])}</p>
<div class="hero-btns"><a class="btn btn-red" href="tel:{TEL}">{icon("phone")} Call {PHONE}</a><a class="btn btn-ghost" href="{SMS_HELLO}">{icon("sms")} Text your location</a></div>{timechip}</div>{img}</div></section>'''
    # body
    body = ""
    if slug == "pre-purchase-inspection":
        body += f'''<section class="svc-body"><div class="wrap insp-grid"><div class="prose reveal"><h2 class="h3">What you get</h2>{"".join(f"<p>{E(p)}</p>" for p in s["paras"][1:])}<p>Every inspection follows the same written checklist, and you get that checklist back with the mechanic's notes. Here is what is on it.</p></div>{clipboard(d, full=True)}</div></section>
<section class="not-sec"><div class="wrap narrow"><div class="sec-head reveal"><p class="eyebrow mono">Know the limits</p><h2>What it isn't.</h2></div><div class="not-grid">{"".join(f'<div class="not reveal">{icon("warn")}<p>{E(p)}</p></div>' for p in s["notpara"])}</div>
<div class="note reveal">{icon("pin")}<p><b>{E(s["items"][0][0])}:</b> {E(s["items"][0][1])}</p></div>
<p class="reveal">Every inspection is done under our <a href="../../inspection-agreement/">Pre-Purchase Inspection Agreement</a>. It's short and worth reading before you book.</p></div></section>'''
    elif slug == "more-repairs":
        cards = "".join(f'<article class="more reveal" id="{a}"><span class="more-n mono">{i+1:02d}</span><h2 class="h3">{E(n)}</h2><p>{E(t)}</p></article>' for i, (a, n, t) in enumerate(MORE))
        body += f'<section class="svc-body"><div class="wrap"><div class="more-grid">{cards}</div></div></section>'
    else:
        aside = f'''<aside class="wo-card reveal"><p class="mono">WORK ORDER</p><h3>{E(s["name"])}</h3><ul><li>{icon("pin")} At your home, work or roadside</li><li>{icon("clock")} Open 24 hours, 7 days</li><li>{icon("tag")} Upfront pricing, free estimates</li></ul><a class="btn btn-red" href="tel:{TEL}">{icon("phone")} {PHONE}</a><a class="btn btn-ghost-d" href="{SMS_HELLO}">{icon("sms")} Text us</a></aside>'''
        paras = "".join(f"<p>{E(p)}</p>" for p in s["paras"])
        signs = ""
        if s.get("signs"):
            signs = '<h2 class="h3">Signs it\'s time</h2><ul class="signs">' + "".join(f"<li>{icon('warn')}<span>{E(x)}</span></li>" for x in s["signs"]) + "</ul>"
        steps = ""
        if s.get("steps"):
            steps = '<h2 class="h3">Timing belt job, step by step</h2><ol class="steps">' + "".join(f"<li>{E(x)}</li>" for x in s["steps"]) + "</ol>"
        tips = f'<div class="note">{icon("wrench")}<p><b>Between visits:</b> {E(s["tips"])}</p></div>' if s.get("tips") else ""
        body += f'<section class="svc-body"><div class="wrap body-grid"><div class="prose reveal">{paras}{signs}{steps}{tips}</div>{aside}</div></section>'
        if s["items"]:
            tr = "".join(f'<div class="foam-card reveal"><span class="foam-cut">{icon("wrench")}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in s["items"])
            body += f'<section class="tray-sec"><div class="wrap"><div class="sec-head reveal"><p class="eyebrow mono">In this drawer</p><h2>What the job covers.</h2></div><div class="tray-grid">{tr}</div></div></section>'
    h += body
    if faqs: h += faq_block(faqs, f'{E(s["name"])} questions')
    h += f'<section class="rel-sec"><div class="wrap"><p class="eyebrow mono">Same drawer</p><div class="rel-row">{related(s, d)}</div></div></section>'
    h += cta_band(d) + "</main>" + footer(d)
    write(f"services/{slug}/index.html", h)

def reviews_page():
    d = 1
    sch = [biz(True), crumbs([("Home", ""), ("Reviews", "reviews/")])]
    h = head(f"Reviews | {NAME} | {RATING} on Google", f"{NAME} is rated {RATING} from {COUNT} Google reviews. Read what Jacksonville drivers say about mobile repairs done at home, at work and on the roadside.", "reviews/", d, sch)
    h += header(d, "reviews/") + f'''<main id="main"><section class="phero"><div class="hero-steel"></div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>Reviews</span></nav>
<p class="eyebrow mono">Reviews</p><h1>{RATING} on Google.</h1><span class="sr-plain">{NAME} reviews</span><p class="lede">{COUNT} reviews from drivers across Jacksonville. Starters in fifteen minutes, alternators on a Saturday, a breakdown at the airport. Here are some of the tickets.</p>
<p class="peg-rate big">{stars()} <span><b>{RATING}</b> · {COUNT} Google reviews</span></p></div></section>'''
    h += pegboard(len(REVIEWS), d, more=False) + f'<div class="wrap center"><a class="btn btn-ghost" href="{GMAPS}" target="_blank" rel="noopener">Read all {COUNT} on Google ↗</a></div>' + cta_band(d) + "</main>" + footer(d)
    write("reviews/index.html", h)

def about():
    d = 1
    sch = [biz(), crumbs([("Home", ""), ("About", "about/")])]
    h = head(f"About | {NAME} | Jacksonville Mobile Mechanic", f"{NAME} brings a fully equipped mobile workshop to drivers across Jacksonville, FL, 24 hours a day. Upfront pricing, free estimates, and repairs done where the car is.", "about/", d, sch)
    quotes = [(REVIEWS[1], "did a great job explaining everything to me (which is a miracle because I know nothing about cars)"), (REVIEWS[10], "had it fixed and waiting on me when I arrived back today"), (REVIEWS[9], "He diagnosed an issue that a different mechanic had missed")]
    q = "".join(f'<figure class="pull reveal"><blockquote>“{E(t)}”</blockquote><figcaption>{E(r["name"])} · <span class="mono">Google review</span></figcaption></figure>' for r, t in quotes)
    h += header(d, "about/") + f'''<main id="main"><section class="phero has-photo"><div class="hero-steel"></div><div class="wrap phero-grid"><div><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>About</span></nav>
<p class="eyebrow mono">About the shop</p><h1>A shop on wheels.</h1><span class="sr-plain">About {NAME}</span><p class="lede">{NAME} is a mobile repair shop that happens to fit in a van. We drive the tools, the parts and the know-how to wherever your car stopped, any hour of any day.</p>
<div class="hero-btns"><a class="btn btn-red" href="tel:{TEL}">{icon("phone")} Call {PHONE}</a></div></div>
<figure class="phero-photo"><img src="../img/photos/under-the-hood.webp" alt="A mechanic in a hi-vis vest working under the hood" width="900" height="1100" fetchpriority="high"><figcaption class="mono">ON THE JOB · JACKSONVILLE</figcaption></figure></div></section>
<section class="svc-body"><div class="wrap body-grid"><div class="prose reveal">
<h2 class="h3">Why mobile</h2><p>Car trouble is stressful enough without a tow bill and a day in a waiting room. So we built the service around convenience, reliability and transparency. Call or text with your location, and a mechanic comes to your home, your job or the side of the road with a fully equipped mobile workshop.</p>
<h2 class="h3">How we price</h2><p>The cost depends on the service, the vehicle and the parts. You get an upfront quote with no hidden fees before any work begins, and estimates are free.</p>
<h2 class="h3">What we work on</h2><p>Cars, SUVs, trucks, diesels and RVs. Brakes, diagnostics, starters and alternators, fuel pumps, belts, cooling systems, A/C, clutches and transmissions, tune-ups, oil changes, and pre-purchase inspections at the seller's location.</p>
<h2 class="h3">When we work</h2><p>Open 24 hours a day, seven days a week, across Jacksonville and the surrounding communities, from Orange Park to the Beaches.</p></div>
<div class="pulls">{q}</div></div></section>''' + sockets() + strip(d, skip=("under-the-hood",)) + cta_band(d) + "</main>" + footer(d)
    write("about/index.html", h)

def contact():
    d = 1
    sch = [biz(), crumbs([("Home", ""), ("Contact", "contact/")])]
    chips = ["Won't start", "Brakes", "Overheating", "A/C", "Check engine light", "Pre-purchase inspection", "Oil change", "Other"]
    ch = "".join(f'<button type="button" class="chip" aria-pressed="false">{E(c)}</button>' for c in chips)
    h = head(f"Contact | {NAME} | Call or Text (904) 621-7077", "Call or text Tevin's Mobile Mechanics at (904) 621-7077. Open 24 hours, 7 days, across Jacksonville, FL. Tell us where the car is and we'll come to you.", "contact/", d, sch)
    h += header(d, "contact/") + f'''<main id="main"><section class="phero"><div class="hero-steel"></div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>Contact</span></nav>
<p class="eyebrow mono">Contact</p><h1>Where's the car?</h1><span class="sr-plain">Contact {NAME}</span><p class="lede">Call or text with your location and what's going on. We'll confirm availability and get a mechanic headed your way.</p></div></section>
<section class="contact-sec"><div class="wrap contact-grid">
<form class="wo reveal" data-wo onsubmit="return false"><div class="wo-top"><span class="mono">WORK ORDER</span><span class="mono">No. 24/7</span></div>
<label class="wo-f"><span class="mono">01 · Where is the car?</span><input name="where" autocomplete="street-address" placeholder="Street, neighborhood, or a landmark"></label>
<label class="wo-f"><span class="mono">02 · Year, make &amp; model</span><input name="car" placeholder="e.g. 2015 Audi A3"></label>
<fieldset class="wo-f"><legend class="mono">03 · What's it doing?</legend><div class="chips">{ch}</div></fieldset>
<label class="wo-f"><span class="mono">04 · Anything else</span><textarea name="note" rows="3" placeholder="Noises, warning lights, when it started"></textarea></label>
<div class="wo-out"><span class="mono">PREVIEW</span><p data-wo-preview>Hi Tevin, I need a mobile mechanic.</p></div>
<div class="wo-btns"><a class="btn btn-red" data-wo-sms href="{SMS_HELLO}">{icon("sms")} Text this work order</a><a class="btn btn-ghost-d" href="tel:{TEL}">{icon("phone")} Call instead</a></div>
<p class="wo-fine">Opens your phone's messaging app with the details filled in. Nothing is sent until you hit send.</p></form>
<div class="c-cards">
<a class="c-card reveal" href="tel:{TEL}">{icon("phone")}<span class="mono">Call or text</span><b>{PHONE}</b></a>
<div class="c-card reveal">{icon("clock")}<span class="mono">Hours</span><b>Open 24 hours, 7 days</b></div>
<div class="c-card reveal">{icon("pin")}<span class="mono">Service area</span><b>Jacksonville, FL &amp; surrounding communities</b><p>We come to you. Home, work, roadside, or the seller's lot.</p></div>
<a class="c-card reveal" href="{GMAPS}" target="_blank" rel="noopener">{icon("star")}<span class="mono">Google</span><b>{RATING} · {COUNT} reviews</b>{stars()}</a>
</div></div></section>''' + "</main>" + footer(d)
    write("contact/index.html", h)

def agreement():
    d = 1
    lines = [l.strip() for l in AGREEMENT.splitlines()[2:] if l.strip()]
    out = ""; in_list = False
    for l in lines[1:]:
        if re.match(r"^\d+\. ", l):
            if in_list: out += "</ul>"; in_list = False
            out += f"<h2 class='h3'>{E(l)}</h2>"
        elif len(l) < 140 and not l.endswith(":") and out.endswith(("</p>", "</li>")) and ("limitations apply" in out[-200:] or "acknowledges:" in out[-200:] or "related to:" in out[-200:] or "understands that:" in out[-200:] or in_list):
            if not in_list: out += "<ul>"; in_list = True
            out += f"<li>{E(l)}</li>"
        else:
            if in_list: out += "</ul>"; in_list = False
            out += f"<p>{E(l)}</p>"
    if in_list: out += "</ul>"
    sch = [biz(), crumbs([("Home", ""), ("Inspection agreement", "inspection-agreement/")])]
    h = head(f"Pre-Purchase Inspection Agreement | {NAME}", "The agreement that applies to every pre-purchase inspection by Tevin's Mobile Mechanics in Jacksonville, FL.", "inspection-agreement/", d, sch)
    h += header(d) + f'''<main id="main"><section class="phero"><div class="hero-steel"></div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><a href="../services/pre-purchase-inspection/">Inspections</a><span>/</span><span>Agreement</span></nav>
<p class="eyebrow mono">The fine print</p><h1>Inspection agreement.</h1><p class="lede">{E(lines[0])}</p></div></section>
<section class="svc-body"><div class="wrap narrow prose legal">{out}<p><a class="btn btn-red" href="tel:{TEL}">{icon("phone")} Questions? Call {PHONE}</a></p></div></section></main>''' + footer(d)
    write("inspection-agreement/index.html", h)

def notfound():
    h = head(f"Wrong socket | {NAME}", "That page isn't in the toolbox.", "404.html", 0, [], "nf")
    h = h.replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"')
    h += header(0) + f'''<main id="main"><section class="nf-sec"><div class="hero-steel"></div><div class="wrap nf">
<svg class="nf-socket" viewBox="0 0 240 240" aria-hidden="true"><circle cx="120" cy="120" r="100" fill="#1b1f25" stroke="#8C9096" stroke-width="8"/><polygon points="120,58 174,89 174,151 120,182 66,151 66,89" fill="#05070A" stroke="#C9CCD0" stroke-width="5"/><g class="nf-bolt"><polygon points="120,84 151,102 151,138 120,156 89,138 89,102" fill="#F2003C"/></g><text x="120" y="226" text-anchor="middle" font-family="monospace" font-size="16" fill="#C9CCD0">404 mm</text></svg>
<p class="eyebrow mono">Error 404</p><h1>Wrong socket size.</h1><p class="lede">That page isn't in the toolbox. Try one of these instead.</p>
<div class="hero-btns"><a class="btn btn-red" href="/">Back to the shop</a><a class="btn btn-ghost" href="services/">All services</a><a class="btn btn-ghost" href="tel:{TEL}">{icon("phone")} {PHONE}</a></div></div></section></main>''' + footer(0)
    # absolute paths for 404 served at any depth
    h = re.sub(r'(href|src)="(?!https?:|tel:|sms:|#|/|mailto:)([^"]*)"', lambda m: f'{m.group(1)}="{REPO}{m.group(2)}"', h)
    h = h.replace(f'href="/"', f'href="{REPO}"').replace(f'href="{REPO}./"', f'href="{REPO}"')
    write("404.html", h)

def build():
    for sub in ["services", "reviews", "about", "contact", "inspection-agreement", "img/photos", "fonts"]:
        pass
    if (OUT / "services").exists(): shutil.rmtree(OUT / "services")
    (OUT / "img/photos").mkdir(parents=True, exist_ok=True)
    (OUT / "fonts").mkdir(exist_ok=True)
    for f in (G / "fonts").glob("*.woff2"): shutil.copy(f, OUT / "fonts" / f.name)
    for f in (G / "photos").glob("*.webp"): shutil.copy(f, OUT / "img/photos" / f.name)
    shutil.copy(G / "styles.css", OUT / "styles.css"); shutil.copy(G / "script.js", OUT / "script.js")
    home(); services_hub(); [service(s) for s in SERVICES]; reviews_page(); about(); contact(); agreement(); notfound()
    urls = ["", "services/"] + [f"services/{s['slug']}/" for s in SERVICES] + ["reviews/", "about/", "contact/", "inspection-agreement/"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>2026-12-05</lastmod></url>" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /tevinsmobilemechanics-demo/generator/\nDisallow: /tevinsmobilemechanics-demo/brand/\nSitemap: {BASE}sitemap.xml\n")
    (OUT / "llms.txt").write_text(f"""# {NAME}

> Mobile mechanic in Jacksonville, Florida, open 24 hours a day, 7 days a week. A fully equipped mobile workshop comes to the customer's home, workplace or roadside location. Upfront pricing with no hidden fees and free estimates. Rated {RATING} from {COUNT} Google reviews.

- Phone (call or text): {PHONE}
- Hours: Open 24 hours, Monday through Sunday
- Service area: Jacksonville, FL and surrounding communities (service-area business, no walk-in shop)
- Vehicles: cars, SUVs, trucks, diesel, RVs
- Google: {GMAPS}

## Services
""" + "".join(f"- [{s['name']}]({BASE}services/{s['slug']}/): {s['short']}\n" for s in SERVICES) + f"""
## Pages
- [Reviews]({BASE}reviews/)
- [About]({BASE}about/)
- [Contact]({BASE}contact/)
- [Pre-purchase inspection agreement]({BASE}inspection-agreement/)
""")
    (OUT / ".nojekyll").write_text("")
    print("built", sum(1 for _ in OUT.rglob("*.html")), "pages")

if __name__ == "__main__":
    build()
