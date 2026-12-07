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
        wf='/tmp/holowebm/'+name[:-4]+'.webm'
        if not os.path.exists(wf): import subprocess; subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(H,name),'-c:v','libvpx','-b:v','500k','-g','1','-deadline','realtime','-cpu-used','8','-an',wf])
        data=open(wf,'rb').read(); rg=route.request.headers.get('range'); hd={'Access-Control-Allow-Origin':'*','Content-Type':'video/webm','Accept-Ranges':'bytes'}
        if rg:
          a,_,b2=rg.replace('bytes=','').partition('-'); a=int(a); b2=int(b2) if b2 else len(data)-1; hd['Content-Range']=f'bytes {a}-{b2}/{len(data)}'; return await route.fulfill(status=206, body=data[a:b2+1], headers=hd)
        return await route.fulfill(body=data, headers=hd)
      f=os.path.join(H,'lines',name) if '/lines/' in u else os.path.join(H,'ah',name) if '/ah/' in u else os.path.join(H,name)
      await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    st=lambda: pg.evaluate("()=>[__holo.mode, __holo.state, __holo.file, __holo.mimeQ&&__holo.mimeQ.phase]")
    q=lambda: pg.evaluate("()=>document.querySelector('.l20q-q').textContent")
    await cmd('hologram'); await pg.wait_for_timeout(5000)
    for c in ['rung 4','rung 5','rung 6']:
      await cmd(c); await pg.wait_for_timeout(2600); print(c, '|', (await q())[:200])
    await pg.wait_for_timeout(1500); await pg.screenshot(path='/home/claude/shots/v382_r6.png')
    await cmd('rung 7'); await pg.wait_for_timeout(2500); print('r7 |', (await q())[:120]); await pg.screenshot(path='/home/claude/shots/v382_r7.png')
    await cmd('end lesson'); await pg.wait_for_timeout(500)
    # zoom into Hologram.play, make her play clips: signals?
    await cmd('zoom pick'); await pg.wait_for_timeout(1200)
    sig=[]
    for k in range(6):
      await pg.evaluate("()=>{__holo.gestureUntil=0;__holo.talking=false;__holo.react('nod')}"); await pg.wait_for_timeout(250)
      if k==2: await pg.screenshot(path='/home/claude/shots/v382_sig.png')
    print('levels', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas:not(.l20q-lens-ov)').length"))
    # pull a line off the 'all' card (the first card) sideways
    r=await pg.evaluate("""()=>{const cs=[...document.querySelectorAll('.l20q-lens canvas:not(.l20q-lens-ov)')];const c=cs[0];const b=c.getBoundingClientRect();const x0=b.x+30,y0=b.y+22+5*9+4;
      const ev=(t,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'}));
      ev('pointerdown',x0,y0);for(let k=1;k<=8;k++)ev('pointermove',x0+k*20,y0+k*12);ev('pointerup',x0+160,y0+96);return [x0,y0]}""")
    await pg.wait_for_timeout(800); print('after pull', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas:not(.l20q-lens-ov)').length")); await pg.screenshot(path='/home/claude/shots/v382_pull.png')
    await cmd('close'); await pg.wait_for_timeout(600)
    # long-press the code strip
    bb=await pg.evaluate("()=>{const e=document.querySelector('.l20q-ban');if(!e||e.hidden)return null;const b=e.getBoundingClientRect();return [b.x+b.width*.4,b.y+b.height/2]}"); print('strip', bb)
    if bb:
      await pg.mouse.move(bb[0],bb[1]); await pg.mouse.down(); await pg.wait_for_timeout(700); await pg.mouse.up(); await pg.wait_for_timeout(900)
      print('long-press opened', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas:not(.l20q-lens-ov)').length")); await pg.screenshot(path='/home/claude/shots/v382_grab.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
