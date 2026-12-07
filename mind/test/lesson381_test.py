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
    for c in ['teach me','rung 2','lesson 8','lesson 9','lesson 10','lesson 11','lesson 12']:
      await cmd(c); await pg.wait_for_timeout(2600 if c!='lesson 12' else 6000); print(c, '|', (await q())[:400], '|', await st())
      await pg.screenshot(path=f'/home/claude/shots/v381_{c.replace(" ","_")}.png')
    await cmd('zoom matvec'); await pg.wait_for_timeout(1500); await pg.screenshot(path='/home/claude/shots/v381_zoom.png')
    n0=await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas').length"); print('lens levels', n0)
    # pinch in on the top canvas -> back
    r=await pg.evaluate("""()=>{const cs=[...document.querySelectorAll('.l20q-lens canvas')];const c=cs[cs.length-1];const b=c.getBoundingClientRect();const cx=b.x+b.width/2,cy=b.y+60;
      const ev=(t,id,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:id,clientX:x,clientY:y,bubbles:true,pointerType:'touch'}));
      ev('pointerdown',1,cx-80,cy);ev('pointerdown',2,cx+80,cy);ev('pointermove',1,cx-30,cy);ev('pointermove',2,cx+30,cy);ev('pointerup',1,cx-30,cy);ev('pointerup',2,cx+30,cy);return 1}""")
    await pg.wait_for_timeout(600); print('after pinch in', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas').length"))
    r=await pg.evaluate("""()=>{const cs=[...document.querySelectorAll('.l20q-lens canvas')];const c=cs[cs.length-1];const b=c.getBoundingClientRect();const cx=b.x+b.width/2,cy=b.y+40;
      const ev=(t,id,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:id,clientX:x,clientY:y,bubbles:true,pointerType:'touch'}));
      ev('pointerdown',1,cx-20,cy);ev('pointerdown',2,cx+20,cy);ev('pointermove',1,cx-60,cy);ev('pointermove',2,cx+60,cy);ev('pointerup',1,cx-60,cy);ev('pointerup',2,cx+60,cy);return 1}""")
    await pg.wait_for_timeout(900); print('after pinch out', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas').length")); await pg.screenshot(path='/home/claude/shots/v381_pinch.png')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
