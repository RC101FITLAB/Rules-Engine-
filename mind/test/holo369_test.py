import asyncio, os
from playwright.async_api import async_playwright
H='/home/claude/rules-engine-/mind/holo'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url.split('?')[0]; name=u.split('/')[-1]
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
    st=lambda: pg.evaluate("()=>[__holo.mode, __holo.state, __holo.file, __holo.wearing, __holo.costumed, (__holo.cq||[]).map(x=>x.file), __holo.cap&&__holo.cap.text]")
    await cmd('inconceivable'); await pg.wait_for_timeout(1500); print('start:', await st())
    await pg.wait_for_timeout(4000); print('dressing:', await st()); await pg.screenshot(path='/home/claude/shots/v368_gob.png')
    await pg.wait_for_timeout(8000); print('rest:', await st())
    await cmd('1'); await pg.wait_for_timeout(1500); print('dent beat:', await st())
    await pg.wait_for_timeout(8000); await cmd('2'); await pg.wait_for_timeout(1000); print('swap->both? :', await st())
    await pg.wait_for_timeout(9000); print('voiced:', await st())
    await cmd('quit'); await pg.wait_for_timeout(1200); print('quit:', await st()); await pg.wait_for_timeout(2500); print('back:', await st())
    await cmd('tanagra'); await pg.wait_for_timeout(6000); print('tanagra:', await st()); await pg.screenshot(path='/home/claude/shots/v368_tan.png')
    await cmd('quit'); await pg.wait_for_timeout(3000)
    await cmd('in the pale moonlight'); await pg.wait_for_timeout(2000); await pg.wait_for_timeout(5000); print('log scene:', await st()); await cmd('quit'); await pg.wait_for_timeout(1000)
    await pg.wait_for_timeout(9000); await cmd('play the flute'); await pg.wait_for_timeout(7000); print('flute:', await st()); await pg.screenshot(path='/home/claude/shots/v369_flute.png'); await cmd('quit'); await pg.wait_for_timeout(9000)
    await cmd('goodnight'); await pg.wait_for_timeout(1500); print('goodnight:', await st()); await pg.wait_for_timeout(9000); print('after goodnight:', await st())
    await pg.mouse.click(195,500); await pg.wait_for_timeout(300)
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
