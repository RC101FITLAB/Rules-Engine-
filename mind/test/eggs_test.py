import asyncio, json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3500)
    q=lambda: pg.evaluate("()=>[document.querySelector('.l20q-q').textContent,[...document.querySelectorAll('.l20q-ch button')].map(b=>b.textContent).join(',')]")
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    before=await q(); print('before', before); await cmd('tears'); await pg.wait_for_timeout(500); print('plain tears ->', await q())
    # rain
    await cmd('tears in rain'); await pg.wait_for_timeout(600); print('rain1', await q()); await pg.screenshot(path='/home/claude/shots/egg_rain1.png')
    for i in range(30):
      await pg.wait_for_timeout(400); s=await q()
      if 'keep' in s[0]: break
    print('rain2', s); await pg.mouse.move(120,400); await pg.mouse.down(); await pg.mouse.move(220,420); await pg.mouse.move(240,520); await pg.mouse.move(130,540); await pg.mouse.up()
    await pg.wait_for_timeout(900); await pg.screenshot(path='/home/claude/shots/egg_rain2.png'); await pg.wait_for_timeout(1500); print('rain3', await q(), await pg.evaluate("()=>{const e=document.querySelector('.l20q-emo');return e&&!e.hidden&&e.dataset.name}"))
    await pg.wait_for_timeout(3500); print('restored', await q())
    # watch
    await cmd('check the second hand'); await pg.wait_for_timeout(700); print('watch1', await q())
    for d in [0,300,300,600,200]: await pg.wait_for_timeout(d); await pg.mouse.click(195,380)
    await pg.wait_for_timeout(1700); await pg.screenshot(path='/home/claude/shots/egg_watch1.png'); await pg.wait_for_timeout(2600); print('watch2', await q())
    await cmd('yes'); await pg.wait_for_timeout(400)
    for d in [0,500,200,500]: await pg.wait_for_timeout(d); await pg.mouse.click(195,380)
    await pg.wait_for_timeout(5200); await pg.screenshot(path='/home/claude/shots/egg_watch2.png'); print('watch3', await q(), await pg.evaluate("()=>document.querySelector('.l20q-emo')?.dataset.name"))
    await pg.wait_for_timeout(3500); print('restored', await q())
    # screw
    await cmd('one screw left'); await pg.wait_for_timeout(800); print('screw1', await q(), await pg.evaluate("()=>document.querySelector('.l20q').style.transform")); await pg.screenshot(path='/home/claude/shots/egg_screw.png')
    await cmd('give it a shake'); await pg.wait_for_timeout(1600); print('screw2', await q())
    await cmd('keep it'); await pg.wait_for_timeout(600); print('screw3', await q(), await pg.evaluate("()=>[document.querySelector('.l20q').style.transform, document.querySelector('.l20q-emo')?.dataset.name]"))
    await pg.wait_for_timeout(3500); await cmd('one screw left'); await pg.wait_for_timeout(1300); await pg.screenshot(path='/home/claude/shots/egg_screw2.png'); await pg.wait_for_timeout(2000); print('screw again', await q())
    await cmd('bye'); await pg.wait_for_timeout(500); print('redlight', await pg.evaluate("()=>document.querySelector('.l20q-x:not(.l20q-new)').className"))
    await pg.wait_for_timeout(2300); print('closed after goodbye', await pg.evaluate("()=>!document.querySelector('.l20q input').offsetParent"))
    print(json.dumps({'errors':errs})); await b.close()
asyncio.run(main())
