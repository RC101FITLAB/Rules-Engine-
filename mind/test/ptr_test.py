import asyncio, os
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
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3000)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('how do you work?'); await pg.wait_for_timeout(14000)
    await cmd('what is the bottom row')
    for k in range(40):
      await pg.wait_for_timeout(100)
      if await pg.evaluate("()=>!!document.querySelector('.l20q-ptr')"): break
    await pg.wait_for_timeout(600)
    print(await pg.evaluate("()=>{const h=document.querySelector('.l20q-field'),c=h.querySelector('canvas'),bx=document.querySelector('.l20q');const a=h.getBoundingClientRect(),r=c.getBoundingClientRect(),b=bx.getBoundingClientRect();return {host:[a.top,a.bottom],canvas:[r.top,r.bottom],box:[b.top,b.bottom]}}"))
    print(await pg.evaluate("()=>{const d=document.querySelector('.l20q-ptr');if(!d)return null;const cs=getComputedStyle(d);const r=d.getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+1);return [cs.opacity,cs.borderTopStyle,cs.zIndex,r.top,r.height,e&&e.className]}"))
    await pg.screenshot(path='/home/claude/shots/guide.png', clip={'x':0,'y':560,'width':390,'height':240})
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
