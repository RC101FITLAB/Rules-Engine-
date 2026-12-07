import asyncio, os
from playwright.async_api import async_playwright
H='/home/claude/rules-engine-/mind/holo'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url.split('?')[0]; name=u.split('/')[-1]
      if '/touch/' in u:
        rel=u.split('/touch/')[1]; ct='text/html' if rel.endswith('.html') else 'text/javascript' if rel.endswith('.mjs') else 'application/json' if rel.endswith('.json') else 'image/jpeg' if rel.endswith('.jpg') else 'video/mp4'
        return await route.fulfill(path=os.path.join(H,'touch',rel), headers={'Access-Control-Allow-Origin':'*','Content-Type':ct})
      if name.endswith('.mp4'):
        data=open('/tmp/holowebm/'+name[:-4]+'.webm','rb').read(); rg=route.request.headers.get('range'); hd={'Access-Control-Allow-Origin':'*','Content-Type':'video/webm','Accept-Ranges':'bytes'}
        if rg:
          a,_,b2=rg.replace('bytes=','').partition('-'); a=int(a); b2=int(b2) if b2 else len(data)-1; hd['Content-Range']=f'bytes {a}-{b2}/{len(data)}'; return await route.fulfill(status=206, body=data[a:b2+1], headers=hd)
        return await route.fulfill(body=data, headers=hd)
      f=os.path.join(H,'lines',name) if '/lines/' in u else os.path.join(H,'ah',name) if '/ah/' in u else os.path.join(H,name)
      await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('show yourself'); await pg.wait_for_timeout(4500)
    st=lambda: pg.evaluate("()=>[__holo.state, __holo.file, __holo.clip&&__holo.clip.variant]")
    R=await pg.evaluate("()=>__holo.rect"); print('rect', {k:round(v) for k,v in R.items()})
    for nm,(x,y) in [('left',(10,R['y']+R['h']*.45)),('right',(R['x']+R['w']*1.4,R['y']+R['h']*.45)),('high',(R['x']+R['w']*.5,R['y']-40)),('low',(R['x']+R['w']*.9,R['y']+R['h']*.95))]:
      ok=await pg.evaluate(f"()=>{{__holo.gestureUntil=0; return __holo.reachTo({{x:{x},y:{y}}})}}"); await pg.wait_for_timeout(2300)
      tip=await pg.evaluate("()=>{const t=__holo.fingertip();return t&&[Math.round(t.x),Math.round(t.y)]}"); print('reach',nm, ok, await st(), 'fingertip', tip, 'quad', await pg.evaluate("()=>{const q=__holo.quad(__holo.rect);return [q.x,q.y,q.w,q.h].map(Math.round)}"))
      await pg.screenshot(path=f'/home/claude/shots/v377_{nm}.png'); await pg.wait_for_timeout(2500)
    await pg.evaluate("()=>__holo.drawAir()"); await pg.wait_for_timeout(2800); print('draw', await st(), 'stroke points', await pg.evaluate("()=>(__holo.stroke||[]).length")); await pg.screenshot(path='/home/claude/shots/v377_draw.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
