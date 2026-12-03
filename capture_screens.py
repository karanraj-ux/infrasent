import asyncio
from playwright.async_api import async_playwright

async def capture():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 900})
        
        # 1. Capture Citizen Portal
        try:
            await page.goto("http://localhost:5173/citizen", wait_until="networkidle")
            await page.wait_for_timeout(1000)
            await page.screenshot(path=r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\screen_citizen.png")
            print("Captured screen_citizen.png")
        except Exception as e:
            print("Error capturing citizen:", e)
            
        # 2. Capture Closure Audit Page
        try:
            await page.goto("http://localhost:5173/audit", wait_until="networkidle")
            await page.wait_for_timeout(1000)
            await page.screenshot(path=r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\screen_audit.png")
            print("Captured screen_audit.png")
        except Exception as e:
            print("Error capturing audit:", e)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture())
