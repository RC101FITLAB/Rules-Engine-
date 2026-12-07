import asyncio, json
from playwright.async_api import async_playwright
MOCK = """<html><body style="margin:0;background:#3a2a20;color:#fff;font:20px sans-serif;display:flex;align-items:center;justify-content:center;height:100vh">
<div style="width:100%;height:100%;background:linear-gradient(135deg,#5a3b2a,#1c1410);display:flex;align-items:center;justify-content:center">stand-in video</div>
<script>let f=0,t=0,st=-1,src=null;addEventListener('message',e=>{let d=JSON.parse(e.data);if(d.event==='listening'){src=e.source;
 parent.postMessage(JSON.stringify({event:'initialDelivery',info:{duration:185,currentTime:0,videoLoadedFraction:0,playerState:-1}}),'*');
 setTimeout(()=>{st=1;setInterval(()=>{f=Math.min(1,f+.06);t+=1;parent.postMessage(JSON.stringify({event:'infoDelivery',info:{videoLoadedFraction:f,currentTime:t,playerState:st}}),'*')},250)},600)}})</script></body></html>"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('https://www.youtube-nocookie.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body=MOCK))
    await pg.route('https://embed.music.apple.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<body style="background:#222;color:#fff">stand-in music</body>'))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3500)
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    st=lambda: pg.evaluate("()=>{const s=document.querySelectorAll('.l20q-st, .l20q-stat');return [...document.querySelectorAll('*')].filter(e=>e.children.length==0&&/external player/.test(e.textContent)).map(e=>e.textContent)[0]}")
    pg.on('console', lambda m: print('console:', m.text))
    await pg.evaluate("()=>addEventListener('message',e=>console.log('msg', e.origin, String(e.data).slice(0,60)))")
    await cmd('play the inner light'); await pg.wait_for_timeout(300); await cmd('hear picard'); await pg.wait_for_timeout(250)
    await pg.screenshot(path='/tmp/stream_opening.png'); await pg.wait_for_timeout(2600)
    print('status:', await st()); await pg.screenshot(path='/tmp/stream_playing.png')
    print('chips:', await pg.evaluate("()=>[...document.querySelectorAll('.l20q-ch button')].map(b=>b.textContent)"))
    await cmd('soundtrack'); await pg.wait_for_timeout(1200); print('swap:', await st())
    await cmd('quit'); await pg.wait_for_timeout(150); print('after quit src:', await pg.evaluate("()=>{const f=document.querySelector('.l20q-stream');return f&&f.src}"))
    await pg.wait_for_timeout(1200); print('removed:', await pg.evaluate("()=>!document.querySelector('.l20q-stream')"))
    VM='''<body style="margin:0;background:#123;color:#fff">vimeo stand-in<script>addEventListener('message',e=>{const d=JSON.parse(e.data);if(d.method==='addEventListener'&&d.value==='playProgress'){let s=0,f=0;setInterval(()=>{s++;f=Math.min(1,f+.1);parent.postMessage(JSON.stringify({event:'loadProgress',data:{percent:f,duration:60}}),'*');parent.postMessage(JSON.stringify({event:'playProgress',data:{seconds:s,duration:60}}),'*')},250)}});setTimeout(()=>parent.postMessage(JSON.stringify({event:'ready'}),'*'),200)</script></body>'''
    await pg.route('https://player.vimeo.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body=VM))
    await pg.wait_for_timeout(1500)
    await cmd('https://youtu.be/LYTthcDCTtE?si=abc'); await pg.wait_for_timeout(2500); print('yt link:', await st(), '| line:', await pg.evaluate("()=>document.querySelector('.l20q-q').textContent"))
    await pg.screenshot(path='/home/claude/shots/link_yt.png')
    await cmd('stop'); await pg.wait_for_timeout(300); print('stop:', await pg.evaluate("()=>document.querySelector('.l20q-q').textContent"))
    await cmd('https://vimeo.com/76979871'); await pg.wait_for_timeout(2500); print('vimeo:', await st())
    await cmd('stop'); await pg.wait_for_timeout(300)
    await cmd('https://example.com/watch/clip.mp4'); await pg.wait_for_timeout(300); print('other:', await pg.evaluate("()=>document.querySelector('.l20q-q').textContent"))
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
