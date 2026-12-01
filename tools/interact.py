import asyncio
from playwright.async_api import async_playwright
B="http://localhost:8765"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={"width":1440,"height":900}); pg=await ctx.new_page()
        pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
        await pg.goto(B+"/",wait_until="networkidle"); await pg.wait_for_timeout(600)
        await pg.hover(".hlabel[data-house=terra]"); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/i_terra.png")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(200); await pg.mouse.move(5,5)
        await pg.click(".hlabel[data-house=luna]"); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/i_luna.png")
        await pg.click("[data-view=luna] [data-floor=up]"); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/i_lunaup.png")
        await pg.click("[data-view=luna-up] [data-floor=ground]"); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/i_lunagr.png")
        await ctx.close()
        ctx=await b.new_context(viewport={"width":1280,"height":720}); pg=await ctx.new_page()
        await pg.goto(B+"/#open-luna-up",wait_until="networkidle"); await pg.wait_for_timeout(800); await pg.screenshot(path="/tmp/i_l1280.png")
        await pg.goto(B+"/#open-terra",wait_until="networkidle"); await pg.wait_for_timeout(800); await pg.screenshot(path="/tmp/i_t1280.png")
        await ctx.close()
        ctx=await b.new_context(viewport={"width":1024,"height":768},has_touch=True); pg=await ctx.new_page()
        await pg.goto(B+"/",wait_until="networkidle"); await pg.wait_for_timeout(600)
        await pg.tap(".hlabel[data-house=terra]"); await pg.wait_for_timeout(600); await pg.screenshot(path="/tmp/i_tab.png")
        await ctx.close(); await b.close()
        print(errs)
asyncio.run(main())
