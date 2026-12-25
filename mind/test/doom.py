# Doom end to end on GitHub's servers: open Rules Engine, play doom (the real engine from rc101fitlab.github.io/rules-engine-doom),
# report the frame rate it receives, check the new game starts, walk forward, turn and fire with the v6.00 touch controls, and save screenshots.
import asyncio, json, time, sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 800}, device_scale_factor=2); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8000/mind/test/page.html'); await pg.wait_for_timeout(800)
    await pg.mouse.click(195, 400); await pg.wait_for_timeout(2600)
    await pg.evaluate("()=>{addEventListener('message',e=>{const m=e.data||{}; if(m.doom==='frame') window.__fr={w:m.w,h:m.h,rgb:Array.from(m.rgb)}; if(m.doom==='ready') window.__ready={look:!!m.look,weapon:!!m.weapon}})}")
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
    print('the page can turn by an exact amount and pick the next weapon:', await pg.evaluate('()=>window.__ready'), flush=True)
    # v6.00 controls: a stick wherever the left thumb lands, slide on the right to turn, FIRE, USE, GUN, MAP
    dz = await pg.locator('.l20q-dz').bounding_box(); print('controls box:', dz, flush=True)
    sx, sy = dz['x'] + dz['width'] * .22, dz['y'] + dz['height'] * .55
    await pg.mouse.move(sx, sy); await pg.mouse.down(); await pg.mouse.move(sx, sy - 40, steps=4)
    for k in range(3): await pg.wait_for_timeout(700); await pg.screenshot(path=f'doom-1-walk{k}.png')
    fr = await pg.evaluate('()=>window.__fr')
    if fr:
      w, h, rgb = fr['w'], fr['h'], fr['rgb']; ramp = ' .:-=+*#%@'
      print('DOOM FRAME (brightness, while walking):', w, 'x', h)
      for y in range(h): print('|' + ''.join(ramp[min(9, int((rgb[(y*w+x)*3]*.3 + rgb[(y*w+x)*3+1]*.59 + rgb[(y*w+x)*3+2]*.11) / 25.6))] for x in range(w)) + '|')
    await pg.mouse.up(); await pg.wait_for_timeout(300)
    grab = lambda: pg.evaluate('()=>window.__fr && {w:window.__fr.w,h:window.__fr.h,rgb:window.__fr.rgb}')
    def shift(A, B):   # how far the 3D view slid sideways between two frames (columns; positive = the scene moved left, as when turning right)
      if not A or not B or A['w'] != B['w']: return None
      w, h = A['w'], int(A['h'] * .78); L = lambda F, x, y: F['rgb'][(y*w+x)*3]*.3 + F['rgb'][(y*w+x)*3+1]*.59 + F['rgb'][(y*w+x)*3+2]*.11
      best = (1e9, 0)
      for sft in range(-40, 41):
        tot = n = 0
        for y in range(0, h, 2):
          for x in range(max(0, -sft), min(w, w - sft), 2): tot += abs(L(A, x + sft, y) - L(B, x, y)); n += 1
        if n > w * h // 8: best = min(best, (tot / n, sft))
      return best[1]
    await pg.wait_for_timeout(2500)   # let the walk's momentum die down
    i0 = await grab(); await pg.wait_for_timeout(700); i1 = await grab(); idle = shift(i0, i1)
    f0 = await grab()
    tx, ty = dz['x'] + dz['width'] * .62, dz['y'] + dz['height'] * .3
    await pg.mouse.move(tx, ty); await pg.mouse.down()
    for k in range(8): await pg.mouse.move(tx + 5 * (k + 1), ty); await pg.wait_for_timeout(40)   # a slow slide (v6.01: slow slides turn exactly 0.42 degrees a pixel; quick flicks turn further)
    await pg.mouse.up(); await pg.wait_for_timeout(700)
    f1 = await grab(); await pg.screenshot(path='doom-2-turned.png'); turned = shift(f0, f1)
    print('sideways slide of the view (columns): on its own %s, after a 40 px slide on the right %s (about 17 degrees expected)' % (idle, turned), flush=True)
    fb = await pg.locator('.l20q-dz button.go').bounding_box()
    await pg.mouse.move(fb['x'] + fb['width'] / 2, fb['y'] + fb['height'] / 2); await pg.mouse.down(); await pg.wait_for_timeout(900); await pg.mouse.up()
    await pg.screenshot(path='doom-3-fire.png'); print('after walking, turning and firing:', await st(), flush=True)
    ready = await pg.evaluate('()=>window.__ready') or {}
    fails = [n for n, c in (('the page can turn by an exact amount (look)', ready.get('look')), ('the page can pick the next weapon', ready.get('weapon')),
                            ('a slide on the right turns the view to the right', turned is not None and idle is not None and turned >= 6 and abs(idle) <= 2), ('no page errors', not errs)) if not c]
    print(json.dumps({'errors': errs[:10], 'failed': fails})); await b.close()
    if fails: sys.exit(1)   # v6.00 critics: this check used to print and never fail
asyncio.run(main())
