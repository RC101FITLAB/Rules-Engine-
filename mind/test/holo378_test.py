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
    # wake: boot holds in the wake loading loop, awake releases
    await pg.evaluate("()=>__holo.boot()"); await pg.wait_for_timeout(3500); print('booting:', await st(), await pg.evaluate("()=>__holo.hold"))
    await pg.evaluate("()=>{__holo.bootProgress(1,'reading'); __holo.awake()}"); await pg.wait_for_timeout(6500); print('awake:', await st())
    await pg.wait_for_timeout(5000); print('going home:', await st()); await pg.wait_for_timeout(5000); print('home:', await st())
    h=await pg.evaluate("()=>{const o=__holo.on;const b=o.getBoundingClientRect();return [b.x+15,b.y+8,o.style.display]}"); print('home light', h)
    if h[2]!='none': await pg.mouse.click(h[0],h[1]); await pg.wait_for_timeout(1500); print('peek:', await st())
    await pg.wait_for_timeout(6000)
    # mime
    await pg.evaluate("()=>{__holo.userText='how does the 20 questions engine work?'; __holo.gestureUntil=0; __holo.mimeStart(null)}"); await pg.wait_for_timeout(2500); print('mime:', await st())
    await pg.wait_for_timeout(2500); print('mime still:', await st()); await pg.evaluate("()=>__holo.mimeEnd()"); await pg.wait_for_timeout(4000); print('mime end:', await st()); await pg.wait_for_timeout(4000); print('after:', await st())
    # glance + reach toward screen points
    R=await pg.evaluate("()=>__holo.rect")
    await pg.evaluate("()=>{__holo.lookT=0;__holo.state='idle'}"); print('look top-left:', await pg.evaluate(f"()=>{{__holo.lookAt({{x:0,y:0}});return __holo.clip&&0}}")); await pg.wait_for_timeout(600); print('  ->', await st())
    await pg.wait_for_timeout(3000)
    await pg.evaluate(f"()=>{{__holo.state='idle';__holo.reachTo({{x:{R['x']+R['w']*1.3},y:{R['y']+R['h']*.5}}})}}"); await pg.wait_for_timeout(600); print('reach right:', await st())
    await pg.wait_for_timeout(5500)
    # physics: lift / dizzy / stop
    for nm,code in [('lift','__holo.feel({x:0,y:-14})'),('dizzy','[9,-9,9,-9,9].forEach(x=>__holo.feel({x:x,y:0}))'),('stop','__holo.hist2=[[performance.now()-100,0,20]];__holo.feel({x:.5,y:0})')]:
      await pg.evaluate(f"()=>{{__holo.physT=0; __holo.hist2=[]; {code}}}"); await pg.wait_for_timeout(600); print(nm, await st()); await pg.wait_for_timeout(4500)
    # tiny
    await cmd('tiny'); await pg.wait_for_timeout(4500); print('tiny:', await pg.evaluate("()=>{const t=__holo.tiny;return [__holo.mode,t.on,t.st,Math.round(t.px)]}")); await pg.screenshot(path='/home/claude/shots/v378_tiny.png')
    await pg.wait_for_timeout(9000); print('tiny later:', await pg.evaluate("()=>{const t=__holo.tiny;return [t.st,Math.round(t.px),t.target&&Math.round(t.target)]}")); await pg.screenshot(path='/home/claude/shots/v378_tiny2.png')
    await pg.evaluate("()=>{__holo.wordsFlying=true; __holo.tiny.dodgeT=0; __holo.tiny.st='tiny_stand'}"); await pg.wait_for_timeout(700); print('tiny dodge:', await pg.evaluate("()=>__holo.tiny.st")); await pg.evaluate("()=>{__holo.wordsFlying=false}")
    await cmd('big'); await pg.wait_for_timeout(5000); print('big again:', await st(), await pg.evaluate("()=>__holo.tiny.on"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
