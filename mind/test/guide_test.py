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
    for q in ['what are the lines?','what am I looking at','how do you work?','what do the colors mean','is my data private?','what does memory 264 of 1024 mean','what is the bottom row','why does the corner blink','back']:
      await cmd(q); await pg.wait_for_timeout(6000 if q.startswith('what are the lines') else 1800)
      print(f'{q!r:38} -> {(await line())[:110]}  [{(await st())[:70]}]')
    await pg.screenshot(path='/home/claude/shots/guide.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
