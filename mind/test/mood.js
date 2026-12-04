// Wick's moods with the real model: for a handful of chats, the reply, then the odds it gives each mood word after "I feel".
// Reads MIND_SYSTEM, MOODS and the thresholds from a page (default index.html; the next version is tested from mind/test/next.html), so it measures what ships.
const fs = require('fs'), path = require('path'), Mind = require('../engine.js');
const d = process.argv[2], page = fs.readFileSync(process.argv[3] || 'index.html', 'utf8');
const SYSTEM = eval(page.match(/const MIND_SYSTEM = ('(?:[^'\\]|\\.)*');/)[1]), MOODS = eval('(' + page.match(/const MOODS = (\{[\s\S]*?\});/)[1] + ')');
const [, MASS, LEAD] = page.match(/const MOOD_MASS = ([\d.]+), MOOD_LEAD = ([\d.]+)/).map(Number);
const tok = new Mind.Tokenizer(fs.readFileSync(path.join(d, 'tokenizer.json'), 'utf8')), cfg = JSON.parse(fs.readFileSync(path.join(d, 'config.json'), 'utf8'));
const ws = new Mind.WeightStream(), buf = fs.readFileSync(path.join(d, 'model.safetensors'));
for (let o = 0; o < buf.length; o += 1 << 20) ws.feed(new Uint8Array(buf.buffer, buf.byteOffset + o, Math.min(1 << 20, buf.length - o)));
const ids = {}; for (const k in MOODS) ids[k] = [...new Set(MOODS[k].map(w => tok.encode(' ' + w)[0]))];
console.log('mood tokens:', JSON.stringify(Object.fromEntries(Object.entries(MOODS).map(([k, ws]) => [k, ws.map(w => tok.encode(' ' + w).length)]))));
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const end = new Set([tok.special.get('<|im_end|>'), tok.special.get('<|endoftext|>')]);
const chats = ['Hi! Who are you?', 'Tell me a joke.', 'My dog died today.', 'Why do candles burn?', 'You did a great job, thank you!', 'What is 17 times 23?', 'I just got a new job!', 'Are you alive?', 'Can you explain quantum gravity?', 'Goodnight, Wick.'];
let shown = 0;
for (const c of chats) {
  const m = new Mind.Model(cfg, ws.t, 1024); let lg; for (const id of tok.encode(Mind.chatPrompt(SYSTEM, [['user', c]]))) lg = m.step(id);
  const out = [], recent = []; for (let n = 0; n < 80; n++) { const ch = Mind.choose(lg, { temperature: .6, topP: .9, rep: 1.15, recent, rnd }); if (end.has(ch.id)) break; out.push(ch.id); recent.push(ch.id); lg = m.step(ch.id); }
  for (const id of tok.encode('<|im_end|>\n<|im_start|>user\nIn one word, how do you feel right now?<|im_end|>\n<|im_start|>assistant\nI feel')) lg = m.step(id);
  let mx = -Infinity; for (const v of lg) if (v > mx) mx = v; let Z = 0; for (const v of lg) Z += Math.exp(v - mx);
  const p = {}, seen = new Set(); let mass = 0; for (const k in ids) { let s = 0; for (const id of ids[k]) if (!seen.has(id)) { seen.add(id); s += Math.exp(lg[id] - mx) / Z; } p[k] = s; mass += s; }
  const top = Object.entries(p).map(([k, v]) => [k, v / mass]).sort((a, b) => b[1] - a[1]);
  const best = Array.from(lg.keys()).sort((a, b) => lg[b] - lg[a]).slice(0, 5).map(i => `${JSON.stringify(tok.piece(i))} ${(Math.exp(lg[i] - mx) / Z * 100).toFixed(1)}%`);
  const show = mass >= MASS && top[0][1] >= LEAD && top[0][1] >= top[1][1] * 1.5; shown += show;
  console.log(`\n> ${c}\n${JSON.stringify(tok.decode(out))}\nmoods ${(mass * 100).toFixed(1)}% of odds; ${top.slice(0, 4).map(([k, v]) => `${k} ${(v * 100).toFixed(0)}%`).join(', ')}; top next words: ${best.join(', ')}; hologram: ${show}`);
}
console.log(`\nhologram on ${shown} of ${chats.length} replies (thresholds mass ${MASS}, lead ${LEAD})`);
