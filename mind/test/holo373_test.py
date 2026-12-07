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
    st=lambda: pg.evaluate("()=>[__holo.state, __holo.file, (__holo.actQ||[]).map(x=>x.c.file), (__holo.lights||[]).map(l=>l.type)]")
    await cmd('show yourself'); await pg.wait_for_timeout(4500)
    r=await pg.evaluate("()=>{const b=__holo.body.getBoundingClientRect();return [b.x,b.y,b.width,b.height]}")
    async def tap(fx,fy): await pg.mouse.click(r[0]+r[2]*fx, r[1]+r[3]*fy)
    for nm,(fx,fy) in [('hair',(.5,.1)),('face',(.5,.4)),('hand',(.1,.8)),('body',(.5,.8))]:
      await tap(fx,fy); await pg.wait_for_timeout(700); print('tap',nm, await st()); await pg.wait_for_timeout(1800)
    await tap(.5,.4); await pg.wait_for_timeout(80); await tap(.5,.4); await pg.wait_for_timeout(500); print('double', await st()); await pg.wait_for_timeout(1500)
    x,y=r[0]+r[2]*.5, r[1]+r[3]*.6
    await pg.mouse.move(x,y); await pg.mouse.down(); await pg.wait_for_timeout(800); print('hold', await st()); await pg.mouse.up(); await pg.wait_for_timeout(1500)
    await pg.mouse.move(x-40,y); await pg.mouse.down()
    for k in range(10): await pg.mouse.move(x-40+k*8,y+k,steps=2); await pg.wait_for_timeout(60)
    await pg.mouse.up(); await pg.wait_for_timeout(400); print('stroke', await st()); await pg.wait_for_timeout(1500)
    await pg.mouse.move(x,y); await pg.mouse.down()
    for k in range(8): await pg.mouse.move(x+(25 if k%2 else -25),y,steps=2); await pg.wait_for_timeout(40)
    await pg.mouse.up(); await pg.wait_for_timeout(400); print('wiggle', await st()); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>__holo.act('toss_fast',{x:100,y:200})"); await pg.wait_for_timeout(300); print('toss_fast', await st()); await pg.screenshot(path='/home/claude/shots/v373_touch.png')
    await pg.wait_for_timeout(12000); print('settled', await st(), await pg.evaluate("()=>(__holo.lights||[]).map(l=>Math.round(performance.now()-l.t0))"))
    await cmd('play catch'); await pg.wait_for_timeout(5000); print('playground:', await pg.evaluate("()=>[__holo.mode, !__holo.pg.hidden, __holo.pg.firstChild.src.split('/').slice(-2).join('/')]"))
    fr=pg.frames[-1]; print('iframe active mode:', await fr.evaluate("()=>[...document.querySelectorAll('button[data-mode]')].map(b=>b.dataset.mode+(b.getAttribute('aria-pressed')||b.className||'')).join(' ')")); await pg.screenshot(path='/home/claude/shots/v373_catch.png')
    await pg.mouse.click(*(await pg.evaluate("()=>{const b=document.querySelector('.l20q-play-x').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}"))); await pg.wait_for_timeout(4000); print('closed:', await pg.evaluate("()=>[__holo.mode, __holo.pg.hidden]"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
