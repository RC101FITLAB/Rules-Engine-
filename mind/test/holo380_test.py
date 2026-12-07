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
    await cmd('hologram'); await pg.wait_for_timeout(6500); print('show:', await st())
    R=await pg.evaluate("()=>__holo.rect"); print('rect',R)
    # gaze hold, then move her: does the gaze clip change to keep looking at the same point?
    await pg.evaluate("()=>{__holo.gestureUntil=0;__holo.talking=false;__holo.state='idle';__holo.gazeAt({x:5,y:5},9000,'t')}"); await pg.wait_for_timeout(1500); print('gaze TL:', await st(), await pg.evaluate("()=>[__holo.clip&&__holo.clip.look,__holo.holding]"))
    await pg.evaluate("()=>{__holo.pos={x:.95,y:.05}; __holo.layout && __holo.layout()}"); await pg.wait_for_timeout(1500); print('moved:', await pg.evaluate("()=>[__holo.rect.x|0,__holo.rect.y|0,__holo.clip&&__holo.clip.look,__holo.state]"))
    await pg.wait_for_timeout(5000); print('held over loop:', await st()); await pg.wait_for_timeout(4000); print('gaze released:', await st(), await pg.evaluate("()=>__holo.holding"))
    await pg.wait_for_timeout(3000)
    await cmd('popcorn'); await pg.wait_for_timeout(2500); print('popcorn:', await st(), await pg.evaluate("()=>!!__holo.pop"))
    await pg.screenshot(path='/home/claude/shots/v380_popcorn.png')
    await pg.evaluate("()=>{__holo.pop.next=0}"); await pg.wait_for_timeout(1200); print('pop act:', await st())
    await pg.wait_for_timeout(1300); await pg.screenshot(path='/home/claude/shots/v380_popcorn2.png')
    await pg.wait_for_timeout(4500); print('back to watch:', await st())
    await cmd('no more popcorn'); await pg.wait_for_timeout(5000); print('popcorn off:', await st())
    # doze
    await pg.evaluate("()=>{__holo.state='idle';__holo.lastIn=performance.now()-100000;__holo.lastDoze=0}"); await pg.wait_for_timeout(1500); print('doze:', await st(), await pg.evaluate("()=>__holo.holding"))
    await pg.wait_for_timeout(5000); print('still dozing:', await st()); await pg.mouse.click(30,780); await pg.wait_for_timeout(1200); print('startle:', await st())
    await pg.wait_for_timeout(5000)
    await pg.evaluate("()=>{__holo.state='idle';__holo.signal(false)}"); await pg.wait_for_timeout(1000); print('offline:', await st()); await pg.wait_for_timeout(4500)
    await pg.evaluate("()=>{__holo.signal(true)}"); await pg.wait_for_timeout(1000); print('online:', await st()); await pg.wait_for_timeout(4500)
    await pg.evaluate("()=>{__holo.state='idle';__holo.echo()}"); await pg.wait_for_timeout(3200); print('echo:', await st())
    await pg.wait_for_timeout(2500); box=await pg.evaluate("()=>{const r=__holo.rect,h=__holo.F.host.getBoundingClientRect();return [h.left+r.x+r.w/2,h.top+r.y+r.h*.4]}")
    await pg.mouse.click(box[0],box[1]); await pg.wait_for_timeout(300); await pg.mouse.click(box[0],box[1]); await pg.wait_for_timeout(900); print('echo reply:', await st())
    await pg.wait_for_timeout(5000)
    await pg.evaluate("()=>{__holo.state='idle';__holo.narrowed(2000,300)}"); await pg.wait_for_timeout(1000); print('narrowing:', await st()); await pg.wait_for_timeout(5000)
    await pg.evaluate("()=>{__holo.state='idle';__holo.lastG='x';__holo.think()}"); await pg.wait_for_timeout(1000); print('think:', await st()); await pg.wait_for_timeout(5000)
    # lesson with teacher takes and first light
    for c in ['teach me','lesson 2','lesson 3']:
      await cmd(c); await pg.wait_for_timeout(2000); print(c, await st())
    r=await pg.evaluate("()=>{const c=document.querySelector('.l20q-lesson').getBoundingClientRect();return [c.x,c.y,c.width,c.height]}")
    await pg.wait_for_timeout(5000); await pg.mouse.click(r[0]+r[2]/2-84, r[1]+r[3]/2-8); await pg.wait_for_timeout(2600); print('first light:', await st()); await pg.screenshot(path='/home/claude/shots/v380_first.png')
    await cmd('lesson 5'); await pg.wait_for_timeout(1500); print('l5:', await st()); await pg.wait_for_timeout(4500); print('l5 point:', await st())
    await cmd('end lesson')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
