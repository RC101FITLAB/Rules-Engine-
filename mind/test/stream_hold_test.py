import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':800})
    await pg.route('https://www.youtube-nocookie.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<body>x</body>'))
    await pg.goto('file:///home/claude/l20q/RulesEngine.html'); await pg.wait_for_timeout(700); await pg.mouse.click(195,400)
    for i in range(4):
      await pg.wait_for_timeout(250); print(i, await pg.evaluate("()=>document.querySelector('.l20q-q')?.textContent"))
    await pg.fill('.l20q input','https://youtu.be/dQw4w9WgXcQ'); await pg.press('.l20q input','Enter')
    for i in range(12):
      await pg.wait_for_timeout(250); print('after', i, await pg.evaluate("()=>[document.querySelector('.l20q-q')?.textContent, [...document.querySelectorAll('.l20q-ch button')].map(b=>b.textContent).join('|')]"))
    await pg.fill('.l20q input','stop'); await pg.press('.l20q input','Enter')
    for i in range(6):
      await pg.wait_for_timeout(300); print('stopped', i, await pg.evaluate("()=>document.querySelector('.l20q-q')?.textContent"))
    await b.close()
asyncio.run(main())
