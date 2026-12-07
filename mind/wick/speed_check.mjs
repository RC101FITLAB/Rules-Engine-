// v3.75 speed check: Wick's real brain through the page's own engine, plain loop vs WebAssembly SIMD, same questions, greedy
// (temperature 0) so the two runs can be compared word for word. Usage: node speed_check.mjs page.html <hf base> plain|simd
import fs from 'fs';
const [page, BASE, how] = process.argv.slice(2), src = fs.readFileSync(page, 'utf8');
const a = src.lastIndexOf('(function (root) {', src.indexOf('class Tokenizer')), e = "})(typeof self !== 'undefined' ? self : this);", b = src.indexOf(e, a) + e.length;
const module = { exports: {} }; new Function('module', 'self', src.slice(a, b))(module, {}); const Mind = module.exports; if (how === 'plain') Mind.SIMD.on = false;
const SYSTEM = src.match(/const MIND_SYSTEM = '([^']*)'/)[1], get = async n => { const r = await fetch(BASE + n); if (!r.ok) throw new Error(n + ' ' + r.status); return r; };
const cfg = await (await get('config.json')).json(), tok = new Mind.Tokenizer(await (await get('tokenizer.json')).text()), ws = new Mind.WeightStream(), rd = (await get('model.safetensors')).body.getReader();
for (;;) { const { done, value } = await rd.read(); if (done) break; ws.feed(value); }
const model = new Mind.Model(cfg, ws.t, 1024), end = new Set([tok.special.get('<|im_end|>'), tok.special.get('<|endoftext|>')]);
console.log(how, '| SIMD in use:', Mind.SIMD.on, '| memory MB', Math.round(process.memoryUsage().rss / 1e6));
let T0 = performance.now(); const sys = tok.encode(Mind.chatPrompt(SYSTEM, []).replace(/<\|im_start\|>assistant\n$/, '')); for (const id of sys) model.step(id, null); const sysMs = performance.now() - T0;
console.log(`reading his instructions: ${sys.length} tokens in ${(sysMs / 1000).toFixed(1)} s (${(sys.length / sysMs * 1000).toFixed(1)}/s)`);
let toks = 0, ms = 0;
for (const q of ['Hi! Who are you?', 'I feel lonely tonight.', 'What color is the sky?', 'Tell me something nice.']) { model.reset(); for (const id of sys) model.step(id, null);
  let lg; for (const id of tok.encode(`<|im_start|>user\n${q}<|im_end|>\n<|im_start|>assistant\n`)) lg = model.step(id, null); const out = []; const t0 = performance.now();
  for (let n = 0; n < 40; n++) { const ch = Mind.choose(lg, { temperature: 0, rep: 1.15, recent: out.slice(-48), show: 5 }); if (end.has(ch.id)) break; out.push(ch.id); lg = model.step(ch.id, null); }
  const d = performance.now() - t0; toks += out.length; ms += d; console.log(`Q: ${q}\nA: ${out.map(i => tok.piece(i)).join('').trim()}`); }
console.log(`SPEED ${how}: ${(toks / ms * 1000).toFixed(2)} word-pieces per second on the runner`);
