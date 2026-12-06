import asyncio, json, os, sys
from playwright.async_api import async_playwright
MODEL=sys.argv[1] if len(sys.argv)>1 else '/tmp/emo/model'; ORTD='/tmp/ortw/node_modules/onnxruntime-web/dist'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,has_touch=True,is_mobile=True); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append('console:'+m.text) if m.type in('error','warning') else None)
    async def serve(route):
      u=route.request.url; name=u.split('?')[0].split('/')[-1]; d=ORTD if 'jsdelivr' in u else MODEL; f=os.path.join(d,name)
      if not os.path.exists(f): return await route.fulfill(status=404,body='no',headers={'Access-Control-Allow-Origin':'*'})
      ct='application/javascript' if name.endswith(('.js','.mjs')) else 'application/wasm' if name.endswith('.wasm') else 'application/json' if name.endswith('.json') else 'application/octet-stream'
      await route.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*','Content-Type':ct})
    await ctx.route('https://cdn.jsdelivr.net/**',serve); await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/emoji/model/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.tap('#slot'); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('draw an emoji of a cat with a heart')
    st=[]
    for i in range(40):
      await pg.wait_for_timeout(500); s=await pg.evaluate("()=>[document.querySelector('.l20q-q')?.textContent, document.querySelector('.l20q-st, .l20q-status')?.textContent]"); st.append(s)
      if i==6: await pg.screenshot(path='/home/claude/shots/emo1.png')
      if s[0] and s[0].startswith('Here'): break
    await pg.screenshot(path='/home/claude/shots/emo2.png')
    print(st[0], st[-1], 'thumb', await pg.evaluate("()=>{const e=document.querySelector('.l20q-emo'); return e && !e.hidden}"))
    await cmd('make it a robot'); await pg.wait_for_timeout(6000); print(await pg.evaluate("()=>document.querySelector('.l20q-q')?.textContent"))
    await cmd('draw zxqv blorp'); await pg.wait_for_timeout(800); print(await pg.evaluate("()=>document.querySelector('.l20q-q')?.textContent"))
    print(json.dumps({'errors':errs[:6]})); await b.close()
asyncio.run(main())
