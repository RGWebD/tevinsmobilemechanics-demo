import asyncio, sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; OUT=sys.argv[2]; W=int(sys.argv[3]); full=len(sys.argv)>4
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        c=await b.new_context(viewport={"width":W,"height":900 if W>500 else 844},device_scale_factor=1,is_mobile=W<500,has_touch=W<500)
        await c.add_init_script("try{sessionStorage.setItem('tmm-intro','1')}catch(e){}")
        pg=await c.new_page(); errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
        await pg.goto(URL,wait_until="load"); await pg.wait_for_timeout(700)
        if full:
            H=await pg.evaluate("document.body.scrollHeight"); y=0
            while y<H:
                y+=600; await pg.evaluate(f"scrollTo(0,{y})"); await pg.wait_for_timeout(60); H=await pg.evaluate("document.body.scrollHeight")
            await pg.wait_for_timeout(900); await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT,full_page=full); print("errs",errs)
        await b.close()
asyncio.run(main())
