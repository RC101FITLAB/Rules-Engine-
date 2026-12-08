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
    await cmd('hologram'); await pg.wait_for_timeout(6000)
    await pg.evaluate("()=>{for(const c of __holo.clips) if(c.state==='conduct'){c.bpm=100;c.beats=Array.from({length:12},(_, k)=>6+k*14.4);c.playback='loop';c.loop=[6,c.frames-6]}}")
    await cmd('play video'); await pg.wait_for_timeout(1500)
    n=await pg.evaluate("()=>document.querySelectorAll('input[type=file][accept=\"video/*\"]').length"); print('file inputs', n)
    await pg.set_input_files('input[type=file][accept="video/*"]', '/tmp/beat120.webm'); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const v=[...document.querySelectorAll('video')].find(v=>v.src.startsWith('blob:'));if(v){v.muted=false;v.play()}}")
    for k in range(6):
      await pg.wait_for_timeout(2500); print(k, await pg.evaluate("()=>{const v=[...document.querySelectorAll('video')].find(v=>v.src.startsWith('blob:'));return v&&[+v.currentTime.toFixed(1),v.paused,v.ended,Math.round(performance.now()-__music.t)]}"), await pg.evaluate("()=>{const v=__holo.vids[__holo.cur];return [+v.playbackRate.toFixed(3),+(__holo.nudge||0).toFixed(3),__holo.holding]}"), await pg.evaluate("()=>{const M=__music;return [M.src,M.on(),Math.round(M.bpm),+M.conf.toFixed(2),+M.lvS.toFixed(2),+M.voice.toFixed(2),M.beats.length]}"), await st(), await pg.evaluate("()=>document.querySelector('.l20q-status, .l20q-stat') ? '' : ''"))
    await pg.screenshot(path='/home/claude/shots/v385_music.png')
    await pg.evaluate("()=>{const v=[...document.querySelectorAll('video')].find(v=>v.src.startsWith('blob:'));v.pause()}"); await pg.wait_for_timeout(4000); print('stopped', await pg.evaluate("()=>__music.on()"), await st())
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
