import asyncio
from PIL import Image
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=swiftshader", "--enable-webgl"])
        pg = await b.new_page(viewport={"width": 1280, "height": 800})
        # guide click-through
        await pg.goto("http://localhost:8560/fault/sca-iso"); await pg.wait_for_timeout(3000)
        await pg.mouse.click(1000, 400); await pg.wait_for_timeout(1500)   # Start guide
        print("after start:", pg.url)
        await pg.screenshot(path="/tmp/shots/j1_flow.png")
        await pg.mouse.click(300, 400); await pg.wait_for_timeout(1200)    # Done - next
        await pg.screenshot(path="/tmp/shots/j2_flow.png")
        await pg.mouse.click(28, 28); await pg.wait_for_timeout(1500)      # app bar back
        print("after back:", pg.url)
        # LED timing: FAULT fast (0.5/0.5) -> two frames 500 ms apart should differ
        await pg.goto("http://localhost:8560/?tab=leds&leds=fault:fast,run:off"); await pg.wait_for_timeout(3500)
        lit = []
        for i in range(8):
            await pg.screenshot(path=f"/tmp/shots/led_{i}.png")
            await pg.wait_for_timeout(250)
        await pg.screenshot(path="/tmp/shots/j3_leds.png")
        await b.close()
asyncio.run(main())
