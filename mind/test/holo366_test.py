import asyncio, os
from playwright.async_api import async_playwright
H='/home/claude/rules-engine-/mind/holo'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']); ctx=await b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,has_touch=True); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    async def serve(route):
      u=route.request.url.split('?')[0]; name=u.split('/')[-1]
      if name.endswith('.mp4'): return await route.fulfill(path='/tmp/holowebm/'+name[:-4]+'.webm', headers={'Access-Control-Allow-Origin':'*','Content-Type':'video/webm'})
      f=os.path.join(H,'lines',name) if '/lines/' in u else os.path.join(H,name)
      await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    st=lambda: pg.evaluate("()=>[__holo.mode, __holo.state, __holo.file, __holo.cap && __holo.cap.text, Math.round(__holo.zoom*100)/100]")
    await cmd('show yourself'); await pg.wait_for_timeout(400); print('arrive:', await st()); await pg.wait_for_timeout(3600); print('after arrive:', await st()); await pg.screenshot(path='/home/claude/shots/v364_full.png')
    await cmd('can you talk'); await pg.wait_for_timeout(500); print('honest:', await pg.evaluate("()=>document.querySelector('.l20q').innerText.slice(0,400)"))
    await pg.evaluate("()=>__holo.say('success',{force:true})"); await pg.wait_for_timeout(1300); print('line:', await st()); await pg.screenshot(path='/home/claude/shots/v364_line.png')
    await pg.wait_for_timeout(2500); print('line done:', await st())
    # tap her
    r=await pg.evaluate("()=>{const b=__holo.body.getBoundingClientRect();return [b.x,b.y,b.width,b.height]}"); print('body', r)
    await pg.mouse.click(r[0]+r[2]/2, r[1]+r[3]*.2); await pg.wait_for_timeout(600); print('tap:', await st(), await pg.evaluate("()=>__holo.xb.classList.contains('on')"))
    await pg.evaluate("()=>__holo.bigger(1.4)"); await pg.wait_for_timeout(1200); print('zoom:', await st(), await pg.evaluate("()=>[Math.round(__holo.rect.h), Math.round(__holo.rect.y)]")); await pg.screenshot(path='/home/claude/shots/v364_big.png')
    await pg.evaluate("()=>{__holo.react('excited')}"); await pg.wait_for_timeout(2600); print('excited (cue at 1.1s):', await st())
    await pg.evaluate("()=>{__holo.saidT=0}"); await cmd('go small'); await pg.wait_for_timeout(2500); await pg.screenshot(path='/home/claude/shots/v364_small.png')
    # close with x
    r=await pg.evaluate("()=>{const b=__holo.body.getBoundingClientRect();return [b.x,b.y,b.width,b.height]}"); await pg.mouse.click(r[0]+r[2]/2, r[1]+r[3]*.6); await pg.wait_for_timeout(500)
    xr=await pg.evaluate("()=>{const b=__holo.xb.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}"); await pg.mouse.click(*xr); await pg.wait_for_timeout(500); print('closing:', await st(), await pg.evaluate("()=>__holo.departing"))
    await pg.wait_for_timeout(5500); print('closed:', await st(), 'hidden', await pg.evaluate("()=>document.querySelector('.l20q-holo2').hidden"), 'launcher', await pg.evaluate("()=>__holo.on && !__holo.on.hidden"))
    await pg.screenshot(path='/home/claude/shots/v364_launcher.png')
    lr=await pg.evaluate("()=>{const b=__holo.on.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}"); await pg.mouse.click(*lr); await pg.wait_for_timeout(600); print('relaunch:', await st())
    await cmd("compare voices"); await pg.wait_for_timeout(9000); print("compare:", await st(), await pg.evaluate("()=>[__holo.radio, !!__holo.ac]")); await cmd("clean voice"); await pg.wait_for_timeout(300); print("radio after clean:", await pg.evaluate("()=>__holo.radio")); await pg.evaluate("()=>{__holo.handoff(document.querySelector('.l20q input'))}"); await pg.wait_for_timeout(200); await pg.screenshot(path="/home/claude/shots/v366_handoff.png"); print("errors", errs[:3]); await b.close()
asyncio.run(main())
