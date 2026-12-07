import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    tag=lambda: pg.evaluate("()=>{const t=document.querySelector('.l20q-src');return t?t.className+' | '+t.textContent:null}")
    await cmd('talk'); await pg.wait_for_timeout(1500); await cmd('time to die'); await pg.wait_for_timeout(900)
    print('homage:', await tag()); await pg.screenshot(path='/home/claude/shots/rec.png', clip={'x':0,'y':0,'width':390,'height':300})
    await pg.wait_for_timeout(4000); print('status:', await pg.evaluate("()=>document.querySelector('.l20q-st, .l20q-status')?.textContent"))
    await cmd('quit'); await pg.wait_for_timeout(1500)
    await cmd('inconceivable'); await pg.wait_for_timeout(600); print('scene:', await tag()); await cmd('quit'); await pg.wait_for_timeout(2500); print('after quit:', await tag())
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
