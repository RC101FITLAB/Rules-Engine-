import asyncio, os
from playwright.async_api import async_playwright
ORTD='/tmp/ortw/node_modules/onnxruntime-web/dist'; MIND='/home/claude/rules-engine-/mind'; H=MIND+'/holo'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url; rel=u.split('?')[0]
      if 'jsdelivr' in u: f=os.path.join(ORTD, rel.split('/')[-1]); ct='application/javascript' if f.endswith('.js') else 'application/wasm'
      elif rel.endswith('.mp4'): return await route.fulfill(path='/tmp/holowebm/'+rel.split('/')[-1][:-4]+'.webm', headers={'Access-Control-Allow-Origin':'*','Content-Type':'video/webm'})
      else: f=os.path.join(MIND, rel.split('/mind/')[1]); ct='application/json' if f.endswith('.json') else 'text/plain' if f.endswith('.txt') else 'application/octet-stream'
      if not os.path.exists(f): return await route.fulfill(status=404,body='no')
      await route.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*','Content-Type':ct})
    await ctx.route('https://cdn.jsdelivr.net/**',serve); await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('show yourself'); await pg.wait_for_timeout(3500)
    print(await pg.evaluate("()=>window.__feel('My dog is sick and I am scared.')")); await pg.wait_for_timeout(1400)
    await pg.screenshot(path='/home/claude/shots/feelband.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
