"""Snimci sajta na više veličina. python3 tools/shots.py [filter]"""
import asyncio, sys, os
from playwright.async_api import async_playwright
BASE = "http://localhost:8765"
PAGES = ["/", "/terra/", "/luna/", "/terra/tour/", "/luna/tour/", "/book/", "/privacy/", "/sr/", "/sr/luna/"]
SIZES = [(1440, 900), (1280, 720), (390, 844), (375, 667), (1024, 768)]
OUT = "/tmp/shots"
os.makedirs(OUT, exist_ok=True)
flt = sys.argv[1] if len(sys.argv) > 1 else ""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        for (w, h) in SIZES:
            mobile = w < 700
            ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=mobile or w == 1024, is_mobile=mobile, device_scale_factor=1)
            pg = await ctx.new_page()
            pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
            for path in PAGES:
                if flt and flt not in path: continue
                await pg.goto(BASE + path, wait_until="networkidle")
                await pg.wait_for_timeout(700)
                name = f"{OUT}/{path.strip('/').replace('/', '_') or 'home'}_{w}x{h}.png"
                await pg.screenshot(path=name, full_page=path not in ("/", "/sr/") and "tour" not in path)
            await ctx.close()
        await b.close()
        for e in errs: print(e)
asyncio.run(main())
