// The JS engine against the reference: same tokens in, same top choices and greedy text out.
const fs = require('fs'), path = require('path'), Mind = require('../engine.js');
const d = process.argv[2], ref = JSON.parse(fs.readFileSync('ref.json', 'utf8'));
const tok = new Mind.Tokenizer(fs.readFileSync(path.join(d, 'tokenizer.json'), 'utf8')), cfg = JSON.parse(fs.readFileSync(path.join(d, 'config.json'), 'utf8'));
const ids = tok.encode(ref.prompt), same = JSON.stringify(ids) === JSON.stringify(ref.ids);
console.log('tokens match:', same, ids.length, ref.ids.length); if (!same) { console.log('js ', ids.join(' ')); console.log('ref', ref.ids.join(' ')); }
const ws = new Mind.WeightStream(), buf = fs.readFileSync(path.join(d, 'model.safetensors')); let t0 = Date.now();
for (let o = 0; o < buf.length; o += 1 << 20) ws.feed(new Uint8Array(buf.buffer, buf.byteOffset + o, Math.min(1 << 20, buf.length - o)));
console.log('weights:', ws.done(), Object.keys(ws.t).length, 'tensors in', Date.now() - t0, 'ms');
const m = new Mind.Model(cfg, ws.t, 512); let logits; t0 = Date.now();
for (const id of ref.ids) logits = m.step(id);
const top = Array.from(logits.keys()).sort((a, b) => logits[b] - logits[a]).slice(0, 5);
console.log('prompt pass', Date.now() - t0, 'ms;', 'top5 js', top, 'ref', ref.top5, 'logits js', top.map(i => logits[i].toFixed(3)), 'ref', ref.top5_logits);
const gen = []; t0 = Date.now(); let next = Mind.choose(logits, { temperature: 0, rep: 1 }).id;
for (let k = 0; k < 24; k++) { gen.push(next); next = Mind.choose(m.step(next), { temperature: 0, rep: 1 }).id; }
let agree = 0; while (agree < gen.length && gen[agree] === ref.gen[agree]) agree++;
console.log(`24 tokens in ${Date.now() - t0} ms; greedy agrees for ${agree}/24`);
console.log('js :', JSON.stringify(tok.decode(gen))); console.log('ref:', JSON.stringify(ref.text));
console.log('decode(ref.gen) == ref text:', tok.decode(ref.gen) === ref.text);
if (!same || top[0] !== ref.top5[0] || agree < 8) process.exit(1);
