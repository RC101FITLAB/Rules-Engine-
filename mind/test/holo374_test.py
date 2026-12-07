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
    q=lambda: pg.evaluate("()=>[document.querySelector('.l20q').innerText.split('\\n').slice(0,3).join(' | ').slice(0,160), [...document.querySelectorAll('.l20q button')].map(b=>b.textContent).filter(x=>x).slice(0,10).join(', ')]")
    home=await pg.evaluate("()=>{const o=__holo.on;if(!o)return null;const b=o.getBoundingClientRect();return [o.className, o.style.display, Math.round(b.x), Math.round(b.y), !!__holo.ban, __holo.ban&&__holo.ban.open]}")
    print('home:', home); await pg.screenshot(path='/home/claude/shots/v374_home.png')
    if home and home[1]!='none':
      await pg.wait_for_timeout(6000); await pg.mouse.click(home[2]+15, home[3]+8); await pg.wait_for_timeout(1500); print('tap home:', await q(), await pg.evaluate("()=>__holo.mode"))
    await pg.wait_for_timeout(3000); await pg.screenshot(path='/home/claude/shots/v374_menu.png')
    for c in ['script or ai','script or ai 2','script or ai 3','wick secrets','another hint','wick games','wick art','what can you do']:
      await cmd(c); await pg.wait_for_timeout(700); print(c, '->', await q())
    # boot sequence driven by fake progress
    await pg.evaluate("()=>{__holo.show('off')}"); await pg.wait_for_timeout(2500)
    await pg.evaluate("()=>__holo.boot()"); 
    for k in range(6):
      await pg.wait_for_timeout(1000); await pg.evaluate(f"()=>__holo.bootProgress({(k+1)/6}, 'brain')")
    print('booting:', await pg.evaluate("()=>[__holo.mode, Math.round(__holo.build*100)/100, __holo.booting.lines.map(l=>l.tag+':'+l.text)]")); await pg.screenshot(path='/home/claude/shots/v374_boot.png')
    await pg.evaluate("()=>__holo.bootProgress(1,'reading')"); await pg.evaluate("()=>__holo.awake()"); await pg.wait_for_timeout(1500); print('awake:', await pg.evaluate("()=>[__holo.state, __holo.booting&&__holo.booting.done>0]")); await pg.screenshot(path='/home/claude/shots/v374_awake.png')
    await pg.wait_for_timeout(9000); print('home again:', await pg.evaluate("()=>[__holo.mode, __holo.booting]"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
