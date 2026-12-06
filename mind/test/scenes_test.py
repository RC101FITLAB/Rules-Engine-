import asyncio, json
from playwright.async_api import async_playwright
D='/home/claude/rc101-collaboration-repo/shared/wick-dialogues-2026-12-06/'
S=json.load(open(D+'scenes.json'))['scenes']+json.load(open(D+'stewart-tribute.json'))['scenes']
def routes(sc):
  out=[]
  def walk(nid,path):
    n=sc['nodes'][nid]
    if 'choices' not in n: out.append((path,nid)); return
    for i,c in enumerate(n['choices']):
      if c['to'] in [p for p,_ in path]: continue
      walk(c['to'], path+[(nid,i+1)])
  walk(sc['start'],[]); return out
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=1); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(3500)
    q=lambda: pg.evaluate("()=>[document.querySelector('.l20q-q').textContent,[...document.querySelectorAll('.l20q-ch button')].map(b=>b.textContent).join('|')]")
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    await pg.evaluate("()=>{ window.__fast=1 }")
    total=bad=0
    for sc in S:
      for path,end in routes(sc):
        total+=1; await cmd(sc['triggers'][0]); await pg.wait_for_timeout(250)
        for nid,ch in path: await cmd(str(ch)); await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(2900); s=await q()
        if not s[0].startswith('Keepsake:'): bad+=1; print('BAD', sc['id'], path, end, s)
        await cmd('done'); await pg.wait_for_timeout(200)
    print('routes', total, 'bad', bad)
    # learned phrase recall
    await cmd('two lights at the rail'); await pg.wait_for_timeout(400); print('recall:', (await q())[0][:60]); await cmd('quit'); await pg.wait_for_timeout(300)
    # ordinary mention, paraphrase, ambiguity, media
    await cmd('what does darmok mean'); await pg.wait_for_timeout(300); print('mention:', (await q())[0][:70])
    await cmd('inner light'); await pg.wait_for_timeout(300); await cmd('hear picard'); await pg.wait_for_timeout(500)
    print('media panel:', await pg.evaluate("()=>{const m=document.querySelector('.l20q-media'); return m && m.querySelector('iframe').src}"))
    await cmd('banana'); await pg.wait_for_timeout(300); print('ambiguous:', (await q())[0][:80])
    await cmd('quit'); await pg.wait_for_timeout(400); print('media closed:', await pg.evaluate("()=>!document.querySelector('.l20q-media')"), 'restored:', await q())
    print(json.dumps({'errors':errs[:3]})); await b.close()
asyncio.run(main())
