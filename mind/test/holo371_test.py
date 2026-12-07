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
      f=os.path.join(H,'lines',name) if '/lines/' in u else os.path.join(H,'ah',name) if '/ah/' in u else os.path.join(H,name)
      await route.fulfill(path=f, headers={'Access-Control-Allow-Origin':'*','Content-Type':'audio/mpeg' if name.endswith('.mp3') else 'application/json'})
    await ctx.route('https://rc101fitlab.github.io/Rules-Engine-/mind/holo/**',serve)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('show yourself'); await pg.wait_for_timeout(4000)
    seq=await pg.evaluate("""async()=>{const H=__holo,o=[];for(let k=0;k<40;k++){H.state='idle';const c=H.pick(k%3==2?'micro':'idle');o.push(c.file);H.file=c.file;H.hist.push(c.file);if(H.hist.length>12)H.hist.shift()}return o}""")
    print('40 idle picks:', [x.replace('Idle2_','').replace('.mp4','') for x in seq]); print('back-to-back repeats:', sum(1 for a,b in zip(seq,seq[1:]) if a==b))
    r=[]
    for k in range(12): await pg.wait_for_timeout(2500); r.append(await pg.evaluate("()=>__holo.file.replace('Elena_','')+' x'+__holo.vids[__holo.cur].playbackRate.toFixed(2)"))
    print("live:", r)
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
