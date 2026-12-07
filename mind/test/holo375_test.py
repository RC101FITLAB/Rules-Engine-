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
    print('controls:', await pg.evaluate("()=>{const c=__holo.ctl;const b=c.getBoundingClientRect();return [c.hidden,[...c.children].map(x=>x.textContent).join(''),Math.round(b.x),Math.round(b.y)]}"))
    z0=await pg.evaluate("()=>__holo.zoom"); c=await pg.evaluate("()=>{const r=__holo.ctl.children[1].getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); await pg.mouse.click(*c); await pg.wait_for_timeout(300)
    print('plus:', z0, '->', await pg.evaluate("()=>__holo.zoom"))
    c=await pg.evaluate("()=>{const r=__holo.ctl.children[0].getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); await pg.mouse.click(*c); await pg.mouse.click(*c); await pg.wait_for_timeout(300); print('minus x2:', await pg.evaluate("()=>[__holo.zoom.toFixed(2), __holo.mode]"))
    # motion trail
    await pg.evaluate("()=>{__holo.pos={x:100,y:500};__holo.vel={x:14,y:0}}"); await pg.wait_for_timeout(250); print('motion uniform:', await pg.evaluate("()=>__holo.mv&&[__holo.mv.x.toFixed(3),__holo.mv.y.toFixed(3)]")); await pg.screenshot(path='/home/claude/shots/v375_motion.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
