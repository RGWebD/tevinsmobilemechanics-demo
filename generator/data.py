import json, re
from pathlib import Path
G = Path(__file__).resolve().parent

NAME = "Tevin's Mobile Mechanics"
BASE = "https://rgwebd.github.io/tevinsmobilemechanics-demo/"
PHONE = "(904) 621-7077"
TEL = "+19046217077"
SMS = "sms:+19046217077"
RATING, COUNT = "4.8", 288
CITY = "Jacksonville, FL"

def clean(t):
    t = t.replace("Tevins Mobile Mechanics", "Tevin's Mobile Mechanics").replace("Tevin’s Mobile Mechanics", "Tevin's Mobile Mechanics")
    t = re.sub(r"Tevin[’']s Mobile Mechanic\b(?!s)", "Tevin's Mobile Mechanics", t)
    t = t.replace("’", "'")
    sents = re.split(r"(?<=[.!?])\s+", t)
    sents = [s for s in sents if not re.search(r"trustworthy|form above|contact page|right here on the site|go-to", s, re.I)]
    return " ".join(sents).strip()

SRC = json.load(open(G / "src_services.json"))

def std(key):
    v = SRC[key]
    paras = [clean(p) for p in v["paras"]]
    items = [(a, clean(b)) for a, b in v["items"]]
    faqs = [(clean(q), clean(a)) for q, a in v["faqs"]]
    return paras, items, faqs

# drawer groups for the tool chest
DRAWERS = [
    ("01", "Won't start & electrical", "When it clicks, cranks, or won't turn over at all.", ["diagnostics", "more-repairs#alternator", "more-repairs#starter", "more-repairs#ignition", "more-repairs#check-engine", "more-repairs#lights", "more-repairs#windows"]),
    ("02", "Stopping & steering", "Grinding, pulling, a soft pedal.", ["brakes", "more-repairs#steering"]),
    ("03", "Engine care & maintenance", "The routine work that keeps it running.", ["tune-ups", "oil-change", "belts", "fuel-pump", "more-repairs#smog"]),
    ("04", "Heat & cooling", "Overheating engines and warm A/C.", ["radiator", "ac-repair"]),
    ("05", "Drivetrain", "Slipping, grinding, hard shifts.", ["clutch-transmission"]),
    ("06", "Buying, specialty & after hours", "Used-car checks, VWs, diesel, RVs, and the 2 a.m. breakdown.", ["pre-purchase-inspection", "volkswagen", "more-repairs#diesel", "more-repairs#rv", "more-repairs#24-hour"]),
]

SERVICES = []
def add(**k): SERVICES.append(k)

p, it, fq = std("car-diagnostics-jacksonville-fl")
add(slug="diagnostics", name="Car Diagnostics", tag="SCAN", short="Check engine light, misfires, rough idle and warning lights, read and traced at your driveway.",
    h1="Car diagnostics at your driveway", lede="A warning light, a new noise, a car that suddenly drives different. We bring the scanner to the car, read what it has stored, and trace the fault to the part that's actually causing it.",
    photo="engine-bay-silver", paras=p, items=it, faqs=fq, time=("About 1 hour", "Most diagnostic visits"), src="car-diagnostics-jacksonville-fl")
p, it, fq = std("best-brake-service-jacksonville")
add(slug="brakes", name="Brake Replacement & Repair", tag="BRAKES", short="Pads, rotors, calipers and fluid, replaced where the car is parked.",
    h1="Brakes, done where you parked", lede="Grinding, a pulse in the pedal, a soft stop. We inspect pads, rotors, calipers and fluid at your home or work, then replace what's worn with the wheel off in your driveway.",
    photo="curbside-brake-job", paras=p, items=it, faqs=fq, time=("1–2 hours", "Most brake pad jobs"), src="best-brake-service-jacksonville")
p, it, fq = std("car-tune-ups-in-jacksonville-florida")
add(slug="tune-ups", name="Engine Tune-Ups", tag="TUNE", short="Spark plugs, filters, injectors and more, checked and replaced on site.",
    h1="Tune-ups without the waiting room", lede="Spark plugs, air filters, fuel injectors and the rest of the list, checked and replaced at your place so the engine runs smooth and burns less fuel.",
    photo="under-the-hood", paras=p, items=it, faqs=fq, time=None, src="car-tune-ups-in-jacksonville-florida")
p, it, fq = std("oil-change-in-jacksonville-fl")
add(slug="oil-change", name="Mobile Oil Change", tag="OIL", short="Drain, filter and refill with conventional or synthetic, wherever you are.",
    h1="Oil changes in your driveway", lede="Old oil out, new filter on, the right conventional or synthetic oil in. Done clean, wherever the car is sitting, without a trip to the quick-lube line.",
    photo="driveway-ranger", paras=p, items=it, faqs=fq, time=None, src="oil-change-in-jacksonville-fl")
p, it, fq = std("radiator-repair-in-jacksonville-fl")
add(slug="radiator", name="Radiator & Cooling Repair", tag="COOLING", short="Overheating, coolant leaks, fans, water pumps and thermostats.",
    h1="Cooling system & radiator repair", lede="Jacksonville heat is hard on a cooling system. When the gauge climbs or coolant hits the driveway, we find the leak or failed part and fix it where the car is.",
    photo="malibu-hood-up", paras=p, items=it, faqs=fq, time=None, src="radiator-repair-in-jacksonville-fl")
p, it, fq = std("car-ac-repair-and-recharge-in-jacksonville-fl")
add(slug="ac-repair", name="AC Repair & Recharge", tag="A/C", short="Warm air, leaks, compressors and recharges, on site.",
    h1="Car A/C repair & recharge", lede="Warm air in a Florida summer isn't an inconvenience, it's a problem. We find the leak, test the compressor and electrics, and recharge the system at your place.",
    photo="engine-bay-silver", paras=p, items=it, faqs=fq, time=("Under an hour", "Most refrigerant recharges"), src="car-ac-repair-and-recharge-in-jacksonville-fl")

fp = [clean(x) for x in SRC["fuel-pump-repair-jacksonville-fl"]["paras"]]
add(slug="fuel-pump", name="Fuel Pump Repair", tag="FUEL", short="Pressure-tested diagnosis and pump, filter or line repair where you're stranded.",
    h1="Fuel pump repair, wherever it quit", lede="If the fuel pump fails, the car isn't going anywhere, so we come to it. We diagnose the pump, filter and lines, pressure-test what the engine is getting, and replace what's failed.",
    photo="axle-garage", paras=fp[:5], items=[("Diagnosis first", "We pinpoint whether the pump, the filter, or the fuel lines are the source of the problem."), ("Pressure test", "A gauge on the fuel rail confirms what the engine is actually getting."), ("Repair or replace", "Pump, filter or lines, replaced on site with the car where it stopped."), ("Upfront pricing", "No hidden fees. You hear the price before the work starts.")],
    signs=["Clicking from the tank area while the engine runs", "Burning through gas faster than usual", "Sputtering or jerking around 50 mph", "Cranks but won't start"],
    faqs=[("Can a fuel pump be replaced without towing the car?", "Yes. We come to wherever the car stopped, at home, at work, or on the roadside, and do the diagnosis and the replacement there."), ("Is it always the pump?", "No. An empty tank or a blocked fuel filter can look the same, which is why we pressure-test before replacing anything.")], time=None, src="fuel-pump-repair-jacksonville-fl")

ct = SRC["clutch-and-transmission-jacksonville-fl"]
add(slug="clutch-transmission", name="Clutch & Transmission", tag="DRIVETRAIN", short="Slipping, grinding and hard shifts, plus fluid flush and change.",
    h1="Clutch & transmission service", lede="Hard shifts, slipping gears, grinding, cloudy fluid. We check the clutch, the gearbox and the fluid at your place and tell you plainly what it needs.",
    photo="axle-garage", paras=[clean(x) for x in ct["paras"]], items=[(a, clean(b)) for a, b in ct["items"]],
    signs=["Delayed or rough gear changes", "Slipping gears or difficulty shifting", "Grinding noises when changing gears", "Leaking fluid that looks cloudy and feels thick", "The car shakes while in motion", "Burning smells or strange vibrations while driving", "The shifter is hard to move or won't go into gear with the clutch pressed"],
    faqs=[(clean(q), clean(a)) for q, a in ct["faqs"]], time=None, src="clutch-and-transmission-jacksonville-fl")

add(slug="belts", name="Belt & Timing Belt Replacement", tag="BELTS", short="Serpentine, V-belt and timing belt replacement, plus tensioners.",
    h1="Belt & timing belt replacement", lede="Squealing at startup, cracks you can see, dim headlights. We replace serpentine belts, V-belts, timing belts and tensioners where your car is parked.",
    photo="alternator-tailgate",
    paras=["Every vehicle has belts that power its systems, and they need checking and replacing on a schedule. The layout changes with make and model, but the job is the same: catch the wear before the belt slips or snaps.",
           "A general rule of thumb is every 60,000 to 100,000 miles or every 5 years, but the interval varies by vehicle. Not every car has a timing belt; some use a chain or gears. If yours has one, replacing it on time protects the engine."],
    items=[("Serpentine belt", "Also called a drive or fan belt. It runs the alternator, power steering pump, A/C compressor and more."),
           ("V-belt", "Runs alongside the engine and powers components like the power steering pump, A/C compressor and water pump on older layouts."),
           ("Timing belt", "Connects the crankshaft to the camshaft and controls the opening and closing of the valves."),
           ("Belt tensioners", "Hold the belt at the right tension. A worn tensioner lets the belt slip or break and can damage other parts.")],
    signs=["Squealing or screeching from the engine", "Difficulty starting the car", "Visible cracks, fraying or damage on the belt", "Leaking oil", "Weak performance from belt-driven systems, like dimming headlights"],
    steps=["Remove the old timing belt", "Inspect the tensioner and water pump", "Install the new belt and any needed parts, like tensioners and pulleys", "Test the system to make sure it runs right"],
    faqs=[("How often should belts be replaced?", "A general rule is every 60,000 to 100,000 miles or every 5 years, but it varies by make and model. Your owner's manual has the interval for your car."), ("Does every car have a timing belt?", "No. Some engines use a timing chain or gears instead. If yours has a belt, replacing it on schedule matters.")], time=None, src="belt-replacement-jacksonville-fl")

ins = SRC["pre-purchase-car-inspections-in-jacksonville-fl"]
CHECKLIST = [
    ("Computer scan", "We plug in a scanner and read any trouble codes and warning lights the car has stored.", ["Stored trouble codes", "Warning lights"]),
    ("Walkaround", "Body panels, paint, glass, signs of rust or salt damage, and the condition of the seats, carpet, and trim.", ["Body panels & paint", "Glass", "Rust or salt damage", "Seats, carpet & trim"]),
    ("Suspension and brakes", "Tires, what we can see of the pads and rotors, struts and shocks, and bushings.", ["Tires", "Pads & rotors (visible)", "Struts & shocks", "Bushings"]),
    ("Electrical", "Windows, locks, wipers, power seats, mirrors, sunroof, and rear defrost.", ["Windows & locks", "Wipers", "Power seats & mirrors", "Sunroof & rear defrost"]),
    ("Under the hood", "Visible leaks, belts, fluids, battery and charging, the air and cabin filters, and the exhaust.", ["Leaks & fluids", "Belts", "Battery & charging", "Filters & exhaust"]),
    ("Behind the wheel", "How it starts and idles, dash lights, the shifter, steering, the A/C, and every exterior light.", ["Start & idle", "Dash lights & shifter", "Steering & A/C", "Exterior lights"]),
]
add(slug="pre-purchase-inspection", name="Pre-Purchase Car Inspection", tag="INSPECT", short="We meet you at the seller and work through a written six-part checklist.",
    h1="Check it before you buy it", lede="Found a used car? We meet you wherever it's parked, a lot on Atlantic Boulevard, a driveway in Orange Park, a private seller at the Beaches, and work through our written checklist while you're there.",
    photo="truck-front-wheel", paras=[clean(x) for x in ins["paras"][:3]], notpara=[clean(x) for x in ins["paras"][3:6]],
    items=[(a, clean(b)) for a, b in ins["items"]], faqs=[(clean(q), clean(a)) for q, a in ins["faqs"]], time=("45–90 minutes", "Most inspections"), src="pre-purchase-car-inspections-in-jacksonville-fl")

vw = SRC["lets-give-your-volkswagen-a-tlc"]
add(slug="volkswagen", name="Volkswagen Repair", tag="VW", short="Maintenance and repair for VWs at your place, from oil changes to electrical.",
    h1="Volkswagen repair at your place", lede="VWs have their own quirks. We come to you anywhere in Jacksonville and handle the full range of VW maintenance and repair, without a dealer waiting room.",
    photo="knuckle-rotor", paras=[clean(x) for x in vw["paras"]],
    items=[("Maintenance", "Oil changes, fluid services, spark plug replacement and engine tune-ups."), ("Brakes, suspension & steering", "Pads, rotors, calipers, suspension and steering repair."), ("Drivetrain", "Transmission service."), ("Electrical & A/C", "Electrical diagnostics and A/C repair and recharge.")],
    tips=clean(vw["items"][0][1]), faqs=[], time=None, src="lets-give-your-volkswagen-a-tlc")

MORE = [
    ("alternator", "Alternator Repair", "When the alternator stops charging, the battery runs everything until it can't. We test the charging system and replace the alternator where the car died."),
    ("starter", "Starter Replacement", "A click and nothing else usually points at the starter or its wiring. We test it and swap it on site."),
    ("ignition", "Ignition Switch, Lock & Cylinder", "Key won't turn, or turns and nothing happens. We replace ignition switches, locks and cylinders."),
    ("check-engine", "Check Engine Light", "We read the stored codes and trace them to the actual fault before any parts get replaced."),
    ("lights", "Headlight & Tail Light Replacement", "Burned-out bulbs and failed assemblies, front and rear."),
    ("windows", "Window Motors", "Window stuck down before the rain? We replace window motors and regulators."),
    ("steering", "Steering & Suspension", "Tie rods, knuckles and the parts that keep the car tracking straight."),
    ("smog", "Smog System Repair", "Emissions components and the sensors that throw the codes."),
    ("diesel", "Mobile Diesel Mechanic", "Diesel trucks get the same come-to-you service, at home or on the job."),
    ("rv", "Mobile RV Mechanic", "RVs don't fit in most shops. We bring the tools to where it's parked."),
    ("24-hour", "24-Hour Mechanic", "Open 24 hours, seven days. Call or text with your location and we'll confirm availability."),
]
add(slug="more-repairs", name="More Mobile Repairs", tag="MORE", short="Alternators, starters, ignition, lights, window motors, diesel, RVs and 24-hour calls.",
    h1="And the rest of the toolbox", lede="Not every job gets its own page. These are the other repairs we handle on site, from alternators and starters to diesel trucks, RVs and the 24-hour breakdown call.",
    photo="alternator-tailgate", paras=[], items=[], faqs=[], time=None, src=None)

SVC = {s["slug"]: s for s in SERVICES}

RV = json.load(open(G / "src_reviews.json"))
JOBTAG = ["STARTER", "SAME-DAY VISIT", "PRE-PURCHASE ×2", "SAME-DAY FIX", "FUEL SYSTEM", "COOLANT LEAK · AUDI A3", "ALTERNATOR + COILS", "SPARK PLUG · CYL 4", "ALTERNATOR", "SECOND OPINION", "BREAKDOWN AT JIA", "TIE ROD", "REAR CALIPERS · VW CC", "GENERAL REPAIR", "SATURDAY CALL"]
REVIEWS = []
for r, tg in zip(RV, JOBTAG):
    t = r["text"].replace("’", "'").strip()
    if len(t) > 420:
        t = t[:t.rfind(".", 0, 400) + 1] + " …"
    REVIEWS.append(dict(name=" ".join(w[:1].upper()+w[1:] for w in r["name"].split()), text=t, tag=tg, price=(r["tags"] or [None])[-1] if r["tags"] and r["tags"][-1] != "New" else None))

HOME_FAQ = [
    ("Do you really come to my location?", "Yes. We come to you at home, at work, or stranded on the road. No tow truck, no waiting room."),
    ("Are you open 24/7?", "Yes. We're open 24 hours a day, seven days a week, across Jacksonville and the surrounding communities. Call or text with your location and we'll confirm availability."),
    ("How much does mobile repair cost?", "It depends on the service, the vehicle and the parts. You get upfront pricing with no hidden fees before any work begins, and estimates are free."),
    ("What do you work on?", "Cars, SUVs, trucks, diesels and RVs. Brakes, diagnostics, starters, alternators, fuel pumps, belts, cooling, A/C, clutches and transmissions, tune-ups, oil changes and pre-purchase inspections."),
]

AGREEMENT = (Path(G / "src_agreement.txt").read_text() if (G / "src_agreement.txt").exists() else "")
GMAPS = "https://maps.google.com/?cid=5523316766277110278"
