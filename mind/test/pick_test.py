import asyncio, os, json
from playwright.async_api import async_playwright
ORTD='/tmp/ortw/node_modules/onnxruntime-web/dist'; MD='/home/claude/rules-engine-/mind/meaning'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url; name=u.split('?')[0].split('/')[-1]; d=ORTD if 'jsdelivr' in u else MD; f=os.path.join(d,name)
      if not os.path.exists(f): return await route.fulfill(status=404,body='no',headers={'Access-Control-Allow-Origin':'*'})
      ct='application/javascript' if name.endswith(('.js','.mjs')) else 'application/wasm' if name.endswith('.wasm') else 'text/plain' if name.endswith('.txt') else 'application/octet-stream'
      await route.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*','Content-Type':ct})
    await ctx.route('https://cdn.jsdelivr.net/**',serve); await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/meaning/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    line=lambda: pg.evaluate("()=>document.querySelector('.l20q-q').textContent")
    st=lambda: pg.evaluate("()=>{const e=[...document.querySelectorAll('*')].filter(e=>e.children.length==0&&/^Wick ·/.test(e.textContent));return e.length?e[e.length-1].textContent:''}")
    await cmd('you think of something'); await pg.wait_for_timeout(600); print('start:', await line())
    for i in range(30):
      await pg.wait_for_timeout(500); s=await st()
      if 'ready' in s: break
    print('loaded:', s)
    for q in ['is it bigger than a bread box','does it have legs','is it a person','is it a dog','is it from a movie']:
      await cmd(q); await pg.wait_for_timeout(2600); print(f'{q!r:36} -> {await line()}  [{await st()}]')
    await pg.screenshot(path='/home/claude/shots/pick.png')
    await cmd('give up'); await pg.wait_for_timeout(800); print('give up:', await line())
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
