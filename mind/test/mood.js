// Wick's moods with the real model: for a handful of chats, the reply, then the odds it gives each mood word after "I feel",
// weighed against its baseline (the same small-talk probe the app runs at load). The mood code and thresholds are taken from
// the page itself (default index.html; the next version is tested from mind/test/next.html), so this measures what ships.
const fs = require('fs'), path = require('path'), Mind = require('../engine.js');
const d = process.argv[2], page = fs.readFileSync(process.argv[3] || 'index.html', 'utf8'), R = Math.random;
const grab = re => { const m = page.match(re); if (!m) throw new Error('not in page: ' + re); return m[0]; };
// v5.41 fix: since v5.29 the page also carries the music field's own MOODS (song moods, not word lists), which came first and broke this test; match the mind's MOODS by its first entry.
const SYSTEM = eval(page.match(/const MIND_SYSTEM = ('(?:[^'\\]|\\.)*');/)[1]);
eval(grab(/const MOODS = \{ happy: \[[\s\S]*?\};/).replace('const ', 'var ') + grab(/const EMOTES = \[[\s\S]*?\.map\(\(\[e, m, mo\]\) => \(\{ e, m: m\.split\(' '\), mo \}\)\);/).replace('const ', 'var ')
  + grab(/function moodRead[\s\S]*?\n\}\n/) + grab(/const MOOD_MASS = [^;]*;/).replace('const ', 'var '));
const tok = new Mind.Tokenizer(fs.readFileSync(path.join(d, 'tokenizer.json'), 'utf8')), cfg = JSON.parse(fs.readFileSync(path.join(d, 'config.json'), 'utf8'));
const ws = new Mind.WeightStream(), buf = fs.readFileSync(path.join(d, 'model.safetensors'));
for (let o = 0; o < buf.length; o += 1 << 20) ws.feed(new Uint8Array(buf.buffer, buf.byteOffset + o, Math.min(1 << 20, buf.length - o)));
const ids = {}; for (const k in MOODS) ids[k] = [...new Set(MOODS[k].map(w => tok.encode(' ' + w)[0]))];
const ASK = '<|im_start|>user\nIn one word, how do you feel right now?<|im_end|>\n<|im_start|>assistant\nI feel';
function feel(m, before) { const keep = m.pos; let lg; for (const id of tok.encode(before + ASK)) lg = m.step(id);
  let mx = -Infinity; for (const v of lg) if (v > mx) mx = v; let Z = 0; for (const v of lg) Z += Math.exp(v - mx);
  const p = {}, seen = new Set(); let mass = 0; for (const k in ids) { let s = 0; for (const id of ids[k]) if (!seen.has(id)) { seen.add(id); s += Math.exp(lg[id] - mx) / Z; } p[k] = s; mass += s; }
  m.pos = keep; return { p, mass }; }
const sysIds = tok.encode(Mind.chatPrompt(SYSTEM, []).replace('<|im_start|>assistant\n', ''));
const m0 = new Mind.Model(cfg, ws.t, 1024); for (const id of sysIds) m0.step(id);
const base = feel(m0, '<|im_start|>user\nHi.<|im_end|>\n<|im_start|>assistant\nHi! How are you?<|im_end|>\n').p, bt = Object.values(base).reduce((a, b) => a + b);
console.log('baseline:', Object.entries(base).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => `${k} ${(v / bt * 100).toFixed(0)}%`).join(', '));
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const end = new Set([tok.special.get('<|im_end|>'), tok.special.get('<|endoftext|>')]);
const chats = ['Hi! Who are you?', 'Tell me a joke.', 'My dog died today.', 'Why do candles burn?', 'You did a great job, thank you!', 'What is 17 times 23?', 'I just got a new job!', 'Are you alive?', 'Can you explain quantum gravity?', 'Goodnight, Wick.', 'I love you, Wick.', 'Ugh, today was exhausting.'];
let shown = 0;
for (const c of chats) {
  const m = new Mind.Model(cfg, ws.t, 1024); let lg; for (const id of sysIds) lg = m.step(id); for (const id of tok.encode(`<|im_start|>user\n${c}<|im_end|>\n<|im_start|>assistant\n`)) lg = m.step(id);
  const out = [], recent = []; for (let n = 0; n < 70; n++) { const ch = Mind.choose(lg, { temperature: .6, topP: .9, rep: 1.15, recent, rnd }); if (end.has(ch.id)) break; out.push(ch.id); recent.push(ch.id); lg = m.step(ch.id); }
  const { p, mass } = feel(m, '<|im_end|>\n'), M = moodRead(p, mass, base); shown += M.show;
  console.log(`\n> ${c}\n${JSON.stringify(tok.decode(out))}\nmoods ${(mass * 100).toFixed(1)}% of odds; ${M.top.slice(0, 3).map(([k, v]) => `${k} ${(v * 100).toFixed(0)}%`).join(', ')}; stands out: ${M.lead} ${M.lift.toFixed(1)}x usual; hologram: ${M.show ? M.E.e + ' (' + M.E.m.join(' ') + ')' : 'none'}`);
}
console.log(`\nhologram on ${shown} of ${chats.length} replies (thresholds: mood odds >= ${MOOD_MASS}, lift >= ${MOOD_LIFT})`);
