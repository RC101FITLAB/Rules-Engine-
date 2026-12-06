# End to end on GitHub's servers: open Rules Engine, type "talk", load the real model from Hugging Face, say hello, print what comes back.
import asyncio, json, time
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type in ('error', 'warning') else None)
    await pg.add_init_script("""(()=>{const W=window.Worker; window.__mem=[]; window.__wide=0; window.__look=0; window.Worker=class extends W{constructor(...a){super(...a); this.addEventListener('message',e=>{const m=e.data||{}; if(m.ev==='mem') window.__mem.push([m.pos,m.marks.length,!!m.forgot]); if(m.ev==='token'){ if(m.wide) window.__wide=Math.max(window.__wide,m.wide.length); if(m.look&&m.look.length) window.__look++; }})}}})()""")
    await pg.goto('http://localhost:8000/mind/test/page.html'); await pg.wait_for_timeout(800)
    await pg.mouse.click(195, 400); await pg.wait_for_timeout(2600)
    q = lambda: pg.eval_on_selector('.l20q-q span', 'e=>e.textContent'); st = lambda: pg.eval_on_selector('#st', 'e=>e.textContent')
    await pg.fill('.l20q input', 'talk'); await pg.press('.l20q input', 'Enter'); await pg.wait_for_timeout(1500)
    print('ask:', await q(), flush=True)
    await pg.click('.l20q-ch button:text-is("yes")'); t0 = time.time()
    while time.time() - t0 < 400:
      s = await st()
      if 'ready' in s: break
      await pg.wait_for_timeout(2000)
    print('loaded in', round(time.time() - t0), 's:', await q(), '|', await st(), flush=True)
    replies = []
    for msg in ['I love how the neurons move when you think. Tell me what it feels like to choose a word.', 'Hi', 'What is the capital of France?']:
      await pg.fill('.l20q input', msg); await pg.press('.l20q input', 'Enter'); t0 = time.time(); seen = set(); seen_shot = False
      while time.time() - t0 < 240:
        s = await st(); seen.add(s)
        chips = await pg.eval_on_selector_all('.l20q-ch button', 'e=>e.map(x=>x.textContent)')
        if 'again' in chips or 'more' in chips: break
        if time.time() - t0 > 6 and not seen_shot: seen_shot = True; await pg.screenshot(path='mind-thinking.png')
        await pg.wait_for_timeout(500)
      reply = await pg.evaluate("()=>window.__lastReply || ''")
      await pg.wait_for_timeout(1500); r = await q(); replies.append(r)
      print('YOU:', msg); print('MIND (console):', r); print('candidates seen:', list(seen)[:4], flush=True)
    print('MEM events:', len(await pg.evaluate('()=>window.__mem')), 'last:', (await pg.evaluate('()=>window.__mem'))[-3:], 'widest weighed:', await pg.evaluate('()=>window.__wide'), 'tokens with look-backs:', await pg.evaluate('()=>window.__look'), flush=True)
    print('SAME REPLY TWICE:', len(set(replies)) < len(replies), flush=True)
    # wake again: the instructions should come from storage now, and the last exchange is remembered
    await pg.reload(); await pg.wait_for_timeout(800); await pg.mouse.click(195, 400); await pg.wait_for_timeout(2600)
    await pg.fill('.l20q input', 'wick'); await pg.press('.l20q input', 'Enter'); await pg.wait_for_timeout(1500)
    if 'Load it' in (await q()): print('weights were not kept by this test browser; loading again', flush=True); await pg.click('.l20q-ch button:text-is("yes")')
    t0 = time.time(); lines = set()
    while time.time() - t0 < 300:
      s = await st(); lines.add(await q()); lines.add(s)
      if 'ready' in s: break
      await pg.wait_for_timeout(300)
    print('woke again in', round(time.time() - t0), 's:', await q(), '| lines seen:', [l for l in lines if l][:6], flush=True)
    await pg.fill('.l20q input', 'What did I ask you before?'); await pg.press('.l20q input', 'Enter'); t0 = time.time()
    while time.time() - t0 < 200:
      chips = await pg.eval_on_selector_all('.l20q-ch button', 'e=>e.map(x=>x.textContent)')
      if 'again' in chips: break
      await pg.wait_for_timeout(500)
    print('after waking, reply:', await q(), flush=True)
    print('field words:', await pg.evaluate("()=>document.querySelector('.l20q-field') ? 'ok' : 'none'"))
    lit = await pg.evaluate("()=>{const a=document.querySelectorAll('canvas');return a.length}")
    await pg.screenshot(path='mind-shot.png')
    print(json.dumps({'errors': errs[:10], 'canvases': lit})); await b.close()
asyncio.run(main())
