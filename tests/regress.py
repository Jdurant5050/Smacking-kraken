import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':760}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        D=lambda c: pg.evaluate("c => __dbg(c)", c)
        await pg.goto('file:///home/claude/sk-v43/_test.html')
        await pg.evaluate("localStorage.setItem('smackingKraken.v2', JSON.stringify({level:4,score:300,sound:false,story:false,station:true,parts:{wood:20,metal:20,rubber:20,cloth:20,goo:20,junk:20,quack:5}}))"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.mouse.click(200,650); await pg.wait_for_timeout(300)
        print('PASS' if await D('phase')=='play' and await D('isShipLevel()') else 'FAIL', 'battleship level 4 still releases by tap')
        await D("lvlPts=goal()"); await pg.wait_for_timeout(300)
        await D("boss.speed=0; boss.x=kx+off(); tent.on=false"); await pg.mouse.click(200,650); await pg.wait_for_timeout(600)
        print('PASS' if await D("boss.ship===true && targets.some(t=>t.type==='sailor')") else 'FAIL', 'battleship boss still throws sailors')
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-craft'); await pg.wait_for_timeout(150)
        await pg.locator('#c-list button', has_text='Build: Frying pans').click(); await pg.wait_for_timeout(150)
        for i in range(8):
            loc=pg.locator('#bn-btns button:not([disabled])')
            if await loc.count()==0: break
            if 'Back' in await loc.first.inner_text(): break
            await loc.first.click(); await pg.wait_for_timeout(80)
        await pg.wait_for_timeout(1200)
        print('PASS' if await D("S.made.pan===true && S.gear==='pan'") else 'FAIL', 'craft bench still builds gear (frying pans)')
        print('PASS' if not errs else 'FAIL', 'no page errors', errs[:2])
        await b.close()
asyncio.run(main())
