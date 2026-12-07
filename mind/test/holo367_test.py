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
      f=os.path.join(H,'lines',name) if '/lines/' in u else os.path.join(H,name)
      await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    st=lambda: pg.evaluate("()=>[__holo.state, __holo.file, __holo.hold, Math.round(__holo.vids[__holo.cur].currentTime*24)]")
    await cmd('show yourself'); await pg.wait_for_timeout(4200)
    el="document.querySelector('.l20q input')"
    # summon, hold for 4 s (beyond one loop), then reveal
    await pg.evaluate("()=>{__holo.lastG=null; Math.random=()=>0.1; __holo.think()}"); await pg.wait_for_timeout(1500); print('summon:', await st())
    fr=[]
    for k in range(10): await pg.wait_for_timeout(400); fr.append((await st())[3])
    print('hold frames over 4 s (should stay in 44..80 after entry):', fr)
    await pg.evaluate("()=>{window.__landed=0; const f=LINK_FLY=null;}")
    await pg.evaluate(f"()=>__holo.reveal({el}, '')"); await pg.wait_for_timeout(300); print('reveal start:', await st())
    await pg.wait_for_timeout(1400); await pg.screenshot(path='/home/claude/shots/v367_reveal.png'); print('at cue:', await st())
    await pg.evaluate("()=>__holo.setState('nod')"); print('nod during gesture queued:', await pg.evaluate("()=>[__holo.state, __holo.queue]"))
    await pg.wait_for_timeout(4500); print('after reveal:', await st())
    for kind in ['flick','gentle','','']:
      await pg.evaluate(f"()=>{{Math.random=()=>0.5; __holo.gestureUntil=0; __holo.reveal({el}, '{kind}')}}"); await pg.wait_for_timeout(600); print('reveal', repr(kind), '->', await st(), await pg.evaluate("()=>__holo.lastG")); await pg.wait_for_timeout(4500)
    await pg.evaluate("()=>{__holo.lastG=null; Math.random=()=>0.1; __holo.gestureUntil=0; __holo.think()}"); await pg.wait_for_timeout(2500); await pg.evaluate("()=>__holo.dismiss()"); await pg.wait_for_timeout(600); print('dismiss:', await st()); await pg.wait_for_timeout(2500); print('settled:', await st())
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
