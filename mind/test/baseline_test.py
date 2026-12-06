import asyncio, json, random
from playwright.async_api import async_playwright
CALLS=["Cells","Interlinked","Within cells interlinked","Cells","Interlinked","Interlinked","Cells","Within cells interlinked","Cells","Interlinked","Within cells interlinked"]
async def run(name, typer):
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(2500)
    await pg.fill('.l20q input','baseline'); await pg.press('.l20q input','Enter'); await pg.wait_for_timeout(2800)
    q=lambda: pg.evaluate("()=>document.querySelector('.l20q-q').textContent")
    for i,ans in enumerate(CALLS):
      await pg.wait_for_timeout(1500 if i<3 else 1000)
      r=await typer(pg,i,ans)
      if r=='quit': break
    await pg.wait_for_timeout(1800); a=await q(); await pg.wait_for_timeout(1500); b2=await q(); await pg.wait_for_timeout(2400); c=await q()
    chips=await pg.evaluate("()=>[...document.querySelectorAll('.l20q-ch button')].map(b=>b.textContent)"); emo=await pg.evaluate("()=>{const e=document.querySelector('.l20q-emo'); return e&&!e.hidden}")
    if name=='steady': await pg.screenshot(path='/home/claude/shots/bl.png')
    print(name,'|',a,'|',b2,'|',c,'|',chips,'emo',emo, errs[:2]); await b.close()
async def steady(pg,i,ans):
  await pg.click('.l20q input'); await pg.keyboard.type(ans, delay=110+random.randint(-15,15)); await pg.press('.l20q input','Enter')
async def rattled(pg,i,ans):
  await pg.click('.l20q input')
  if i<3: await pg.keyboard.type(ans, delay=110)
  else:
    await pg.wait_for_timeout(2500); 
    for ch in ans: await pg.keyboard.type(ch, delay=0); await pg.wait_for_timeout(random.choice([40,600,90,900,60]))
    await pg.keyboard.press('Backspace'); await pg.keyboard.press('Backspace'); await pg.keyboard.type(ans[-2:], delay=300)
  await pg.press('.l20q input','Enter')
async def personal(pg,i,ans):
  mine={'cells':'rooms','interlinked':'joined','within cells interlinked':'in between'}[ans.lower()]
  await pg.click('.l20q input'); await pg.keyboard.type(mine, delay=120); await pg.press('.l20q input','Enter')
async def dictated(pg,i,ans):
  await pg.fill('.l20q input',ans); await pg.press('.l20q input','Enter')
async def quitter(pg,i,ans):
  if i==1: await pg.fill('.l20q input','quit'); await pg.press('.l20q input','Enter'); return 'quit'
  await steady(pg,i,ans)
async def main():
  for n,f in [('steady',steady),('personal',personal),('rattled',rattled),('dictated',dictated),('quit',quitter)]: await run(n,f)
asyncio.run(main())
async def slow(pg,i,ans):
  await pg.click('.l20q input'); await pg.keyboard.type(ans, delay=420+random.randint(-60,60)); await pg.press('.l20q input','Enter')
async def typo(pg,i,ans):
  a2=ans if i!=5 else ans[:3]+'x'+ans[4:]
  await pg.click('.l20q input'); await pg.keyboard.type(a2, delay=110+random.randint(-15,15)); await pg.press('.l20q input','Enter')
async def main2():
  for n,f in [('slow typist',slow),('one typo',typo)]: await run(n,f)
asyncio.run(main2())
