import asyncio, os
from playwright.async_api import async_playwright
ORTD='/tmp/ortw/node_modules/onnxruntime-web/dist'; MIND='/home/claude/rules-engine-/mind'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-video-capture=/tmp/cam/elena.y4m'])
    ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,permissions=['camera']); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url; rel=u.split('?')[0]
      if 'jsdelivr' in u: f=os.path.join(ORTD, rel.split('/')[-1])
      else: f=os.path.join(MIND, rel.split('/mind/')[1])
      if not os.path.exists(f): return await route.fulfill(status=404,body='no',headers={'Access-Control-Allow-Origin':'*'})
      ct='application/javascript' if f.endswith(('.js','.mjs')) else 'application/wasm' if f.endswith('.wasm') else 'application/json' if f.endswith('.json') else 'text/plain' if f.endswith('.txt') else 'application/octet-stream'
      await route.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*','Content-Type':ct})
    await ctx.route('https://cdn.jsdelivr.net/**',serve); await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    line=lambda: pg.evaluate("()=>document.querySelector('.l20q-q').textContent")
    st=lambda: pg.evaluate("()=>{const e=[...document.querySelectorAll('*')].filter(e=>e.children.length==0&&/^Wick ·/.test(e.textContent));return e.length?e[e.length-1].textContent:''}")
    await cmd('what do you see'); 
    for i in range(30):
      await pg.wait_for_timeout(500)
      if 'eyes:' in await st(): break
    print('line:', await line()); print('status:', await st())
    await pg.screenshot(path='/home/claude/shots/eyes.png')
    await cmd('quit'); await pg.wait_for_timeout(800); print('camera off:', await pg.evaluate("()=>!document.querySelector('.l20q-eyes')"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
