# Doom end to end on GitHub's servers: open Rules Engine, play doom (the real engine from rc101fitlab.github.io/rules-engine-doom),
# report the frame rate it receives, check the new game starts, walk forward and fire, and save screenshots.
import asyncio, json, time
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 800}, device_scale_factor=2); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8000/mind/test/page.html'); await pg.wait_for_timeout(800)
    await pg.mouse.click(195, 400); await pg.wait_for_timeout(2600)
    await pg.evaluate("()=>{addEventListener('message',e=>{const m=e.data||{}; if(m.doom==='frame') window.__fr={w:m.w,h:m.h,rgb:Array.from(m.rgb)}})}")
    await pg.fill('.l20q input', 'play doom'); await pg.press('.l20q input', 'Enter')
    q = lambda: pg.eval_on_selector('.l20q-q span', 'e=>e.textContent'); st = lambda: pg.eval_on_selector('#st', 'e=>e.textContent')
    t0 = time.time(); log = []
    while time.time() - t0 < 120:
      s = await st(); l = await q(); log.append((round(time.time() - t0), l[:40], s))
      if 'fps' in s: break
      await pg.wait_for_timeout(1000)
    print('until first fps:', log[-6:], flush=True)
    for k in range(6): await pg.wait_for_timeout(1000); print(round(time.time() - t0), await q(), '|', await st(), flush=True)
    await pg.screenshot(path='doom-0-started.png')
    btn = lambda k: pg.locator(f'.l20q-dp button[data-k="{k}"]')
    box = await btn('up').bounding_box(); await pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); await pg.mouse.down()
    for k in range(3): await pg.wait_for_timeout(700); await pg.screenshot(path=f'doom-1-walk{k}.png')
    fr = await pg.evaluate('()=>window.__fr')
    if fr:
      w, h, rgb = fr['w'], fr['h'], fr['rgb']; ramp = ' .:-=+*#%@'
      print('DOOM FRAME (brightness, while walking):', w, 'x', h)
      for y in range(h): print('|' + ''.join(ramp[min(9, int((rgb[(y*w+x)*3]*.3 + rgb[(y*w+x)*3+1]*.59 + rgb[(y*w+x)*3+2]*.11) / 25.6))] for x in range(w)) + '|')
      print('RGBDUMP ' + json.dumps(fr))
    await pg.mouse.up(); fb = await btn('fire').bounding_box()
    for k in range(3): await pg.mouse.click(fb['x'] + fb['width'] / 2, fb['y'] + fb['height'] / 2); await pg.wait_for_timeout(250)
    await pg.screenshot(path='doom-2-fire.png'); print('after walking and firing:', await st(), flush=True)
    print(json.dumps({'errors': errs[:10]})); await b.close()
asyncio.run(main())
