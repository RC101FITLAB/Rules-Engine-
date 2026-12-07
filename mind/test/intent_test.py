import asyncio
from playwright.async_api import async_playwright
CASES=["let's play 20 questions","do you want to play twenty questions?","20q","20 questions","play a guessing game","you think of something and i'll guess","I'll think of something, you guess","guess what I'm thinking","can I ask you 20 questions"]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('https://rc101fitlab.github.io/**', lambda r: r.fulfill(status=404, body='x'))
    async def cmd(t): await pg.fill('.l20q input',t); await pg.press('.l20q input','Enter')
    for c in CASES:
      await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400); await pg.wait_for_timeout(1200)
      await cmd(c); await pg.wait_for_timeout(2600)
      print(f'{c!r:42} -> {await pg.evaluate("()=>document.querySelector(\'.l20q-q\').textContent.slice(0,60)")} | {await pg.evaluate("()=>[...document.querySelectorAll(\'.l20q-ch button\')].map(b=>b.textContent).join(\'|\')")}')
    print('errors', errs[:3]); await b.close()
asyncio.run(main())
