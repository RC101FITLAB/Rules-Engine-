import asyncio
from playwright.async_api import async_playwright
MOCK = """<body style="margin:0;background:#3a2a20"><script>let f=0,t=40;addEventListener('message',e=>{let d=JSON.parse(e.data);if(d.event==='listening'){
 parent.postMessage(JSON.stringify({event:'initialDelivery',info:{duration:212,currentTime:t,videoLoadedFraction:0,playerState:-1,videoData:{title:'Rick Astley - Never Gonna Give You Up'}}}),'*');
 setInterval(()=>{f=Math.min(1,f+.06);t+=1;parent.postMessage(JSON.stringify({event:'infoDelivery',info:{videoLoadedFraction:f,currentTime:t,playerState:1}}),'*')},250)}})</script></body>"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    srcs=[]
    async def yt(r): srcs.append(r.request.url); await r.fulfill(status=200, content_type='text/html', body=MOCK)
    await pg.route('https://www.youtube-nocookie.com/**', yt)
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3000)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await cmd('https://youtu.be/dQw4w9WgXcQ'); await pg.wait_for_timeout(2500)
    await pg.click('.l20q-x:not(.l20q-new)'); await pg.wait_for_timeout(800)
    print('saved:', await pg.evaluate("()=>localStorage.getItem('re.resume')")[:0] if False else (await pg.evaluate("()=>localStorage.getItem('re.resume')"))[:120])
    await pg.mouse.click(195,400); await pg.wait_for_timeout(1800)
    print('button:', await pg.evaluate("()=>{const b=document.querySelector('.l20q-resume');return b&&b.textContent}"))
    await pg.screenshot(path='/home/claude/shots/resume.png', clip={'x':0,'y':0,'width':390,'height':420})
    await pg.click('.l20q-resume'); await pg.wait_for_timeout(1200)
    print('resumed src:', srcs[-1].split('?')[1][:80], '|', await pg.evaluate("()=>document.querySelector('.l20q-q').textContent"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
