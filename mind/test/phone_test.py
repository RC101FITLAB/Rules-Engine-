import asyncio, json
from playwright.async_api import async_playwright
MOCK = """<body style="margin:0;background:linear-gradient(135deg,#5a3b2a,#1c1410)"><script>let f=0,t=10;addEventListener('message',e=>{let d=JSON.parse(e.data);if(d.event==='listening'){
 parent.postMessage(JSON.stringify({event:'initialDelivery',info:{duration:212,currentTime:t,videoLoadedFraction:0,playerState:-1,videoData:{title:'Test'}}}),'*');
 setInterval(()=>{f=Math.min(1,f+.04);t+=1;parent.postMessage(JSON.stringify({event:'infoDelivery',info:{videoLoadedFraction:f,currentTime:t,playerState:1}}),'*')},250)}})</script></body>"""
INIT = """window.__sent=[]; window.RCPhone={postMessage:s=>{__sent.push(s); const d=JSON.parse(s); if(d.cmd==='hello') setTimeout(()=>RCPhone.onmessage({data:JSON.stringify({t:'hello',audio:true,app:'1.0.test'})}),50);}, onmessage:null};
setInterval(()=>{ if(!RCPhone.onmessage) return; const r=Math.random();
  RCPhone.onmessage({data:JSON.stringify({t:'tick',rx:Math.floor(r*200000),tx:Math.floor(r*9000),prx:300000,ptx:20000,req:[['rr3---sn.googlevideo.com',false],['www.youtube-nocookie.com',false]]})});
  RCPhone.onmessage({data:JSON.stringify({t:'eq',b:Array.from({length:16},(_,k)=>Math.max(0,Math.min(1,.9-k*.05+Math.random()*.2)))})});
},100); setTimeout(()=>RCPhone.onmessage&&RCPhone.onmessage({data:JSON.stringify({t:'cam',on:true})}),1500); setTimeout(()=>RCPhone.onmessage&&RCPhone.onmessage({data:JSON.stringify({t:'mic',on:true})}),1500);"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script(INIT)
    await pg.route('https://www.youtube-nocookie.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body=MOCK))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    await pg.screenshot(path='/home/claude/shots/phone_idle.png')
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('https://youtu.be/dQw4w9WgXcQ'); await pg.wait_for_timeout(3500)
    await pg.screenshot(path='/home/claude/shots/phone_stream.png')
    print('status:', await pg.evaluate("()=>[...document.querySelectorAll('*')].filter(e=>e.children.length==0&&/external player/.test(e.textContent)).map(e=>e.textContent)[0]"))
    await cmd('open'); await pg.wait_for_timeout(200)
    print('sent:', [json.loads(s).get('cmd') for s in await pg.evaluate("()=>__sent")])
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
