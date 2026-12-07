import asyncio, os
from playwright.async_api import async_playwright
H='/home/claude/rules-engine-/mind/holo'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      name=route.request.url.split('?')[0].split('/')[-1]
      if name.endswith('.mp4'): return await route.fulfill(path='/tmp/holowebm/'+name[:-4]+'.webm', headers={'Access-Control-Allow-Origin':'*','Content-Type':'video/webm'})
      f=os.path.join(H,'lines',name) if '/lines/' in route.request.url else os.path.join(H,name); await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('show yourself'); await pg.wait_for_timeout(700); await pg.screenshot(path='/home/claude/shots/holo_build.png'); await pg.wait_for_timeout(3500); await pg.screenshot(path='/home/claude/shots/holo_full.png')
    g=await pg.evaluate("()=>{const r=document.querySelector('.l20q-holo-grip').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}"); print('grip at', g)
    await pg.mouse.move(g[0],g[1]); await pg.mouse.down()
    for k in range(8): await pg.mouse.move(g[0]-15*k, g[1]-25*k); await pg.wait_for_timeout(30)
    await pg.wait_for_timeout(60); await pg.screenshot(path='/home/claude/shots/holo_drag.png'); await pg.mouse.up(); await pg.wait_for_timeout(1500); await pg.screenshot(path='/home/claude/shots/holo_dropped.png')
    print('tag:', await pg.evaluate("()=>{const t=document.querySelector('.l20q-src');return t&&t.textContent}"))
    await pg.fill('.l20q input','hello the'); await pg.dispatch_event('.l20q input','input'); await pg.wait_for_timeout(1200); print('typing tag:', await pg.evaluate("()=>{const t=document.querySelector('.l20q-src');return t&&t.textContent}"))
    await pg.fill('.l20q input',''); await cmd('go small'); await pg.wait_for_timeout(2500); await pg.screenshot(path='/home/claude/shots/holo_small.png')
    await cmd('voice only'); await pg.wait_for_timeout(2000); await pg.screenshot(path='/home/claude/shots/holo_voice.png', clip={'x':0,'y':500,'width':390,'height':300})
    await cmd('hologram off'); await pg.wait_for_timeout(1500); print('hidden:', await pg.evaluate("()=>document.querySelector('.l20q-holo2').hidden"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
