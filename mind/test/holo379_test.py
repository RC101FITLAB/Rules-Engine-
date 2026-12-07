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
    cv=lambda: pg.evaluate("()=>{const t=document.querySelector('.l20q-src');return t?[t.className,t.textContent,Lantern20Q.CodeView.ids.length,(()=>{const r=t.getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width)]})()]:null}")
    await cmd('hologram'); await pg.wait_for_timeout(6000); print('show:', await st(), await cv())
    await pg.evaluate("()=>{__holo.gestureUntil=0;__holo.act('double_tap',null)}"); await pg.wait_for_timeout(1500); print('act:', await cv())
    await pg.screenshot(path='/home/claude/shots/v379_code.png')
    await pg.evaluate("()=>{__holo.physT=0;__holo.hist2=[];__holo.feel({x:0,y:-14})}"); await pg.wait_for_timeout(1500); print('feel:', await cv())
    await cmd('knock knock'); await pg.wait_for_timeout(1500); print('knock:', await cv()); await pg.wait_for_timeout(3000); print('knock2:', await cv()); await cmd('undress'); await pg.wait_for_timeout(5000)
    await cmd('what is the little tag'); await pg.wait_for_timeout(2500); print('guide:', await cv())
    await pg.screenshot(path='/home/claude/shots/v379_code2.png')
    r=await pg.evaluate("()=>{const t=document.querySelector('.l20q-src');const b=t.getBoundingClientRect();return [b.x+b.width-10,b.y+5]}")
    await pg.mouse.click(r[0],r[1]); await pg.wait_for_timeout(1200); print('lens:', await pg.evaluate("()=>document.querySelectorAll('.l20q-lens canvas').length"))
    await pg.screenshot(path='/home/claude/shots/v379_lens.png')
    await cmd('close')
    # brain source lookup + fake live chain
    await pg.wait_for_timeout(800); await pg.evaluate("()=>{const u=L20Q_CODEMAP.units;let i=-1;u.forEach((x,k)=>{if(x[0]==='Model.step')i=k});Lantern20Q.CodeView.open(i)}"); await pg.wait_for_timeout(1500); await pg.screenshot(path='/home/claude/shots/v379_brain.png')
    await pg.evaluate("()=>{}")
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
