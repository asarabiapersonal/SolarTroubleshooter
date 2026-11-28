"""Click-through test: search, open a card, start a guide, answer, go back."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=swiftshader", "--enable-webgl"])
        pg = await b.new_page(viewport={"width": 1280, "height": 800})
        await pg.goto("http://localhost:8560/"); await pg.wait_for_timeout(3500)
        await pg.mouse.click(600, 178); await pg.wait_for_timeout(300)
        await pg.keyboard.type("isolation"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="/tmp/shots/i1_search.png")
        await pg.mouse.click(300, 420); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="/tmp/shots/i2_card.png"); print("url after card:", pg.url)
        await b.close()
asyncio.run(main())
