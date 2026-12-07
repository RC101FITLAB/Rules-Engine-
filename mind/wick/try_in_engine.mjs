// Runs a Wick model through the page's own engine (the Mind code in ui.js) and prints real replies, speed and size.
// Usage: node try_in_engine.mjs path/to/ui.js https://huggingface.co/<repo>/resolve/main/
import fs from 'fs';
const [ui, BASE] = process.argv.slice(2), src = fs.readFileSync(ui, 'utf8');
const a = src.lastIndexOf('(function (root) {', src.indexOf('class Tokenizer')), endTxt = "})(typeof self !== 'undefined' ? self : this);", b = src.indexOf(endTxt, a) + endTxt.length;
const module = { exports: {} }; new Function('module', 'self', src.slice(a, b))(module, {}); const Mind = module.exports;
const SYSTEM = src.match(/const MIND_SYSTEM = '([^']*)'/)[1];
const get = async n => { const r = await fetch(BASE + n); if (!r.ok) throw new Error(n + ' ' + r.status); return r; };
const cfg = await (await get('config.json')).json(); console.log('model', BASE, 'layers', cfg.num_hidden_layers, 'dim', cfg.hidden_size);
const tok = new Mind.Tokenizer(await (await get('tokenizer.json')).text());
const res = await get('model.safetensors'); console.log('download bytes', res.headers.get('content-length'));
const ws = new Mind.WeightStream(), rd = res.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; ws.feed(value); }
const model = new Mind.Model(cfg, ws.t, 1024); console.log('heap MB', Math.round(process.memoryUsage().rss / 1e6));
const end = new Set([tok.special.get('<|im_end|>'), tok.special.get('<|endoftext|>')]);
const Q = ['Hi! Who are you?', 'What is your name?', 'Do you have feelings?', 'I feel lonely tonight.', 'What color is the sky?', 'Can you play twenty questions with me?', 'Tell me something nice.', 'My dog died today.'];
for (const q of Q) { model.reset(); const ids = tok.encode(Mind.chatPrompt(SYSTEM, [['user', q]])); let lg; for (const id of ids) lg = model.step(id, null);
  const out = []; const t0 = Date.now(), recent = [];
  for (let n = 0; n < 80; n++) { const ch = Mind.choose(lg, { temperature: .6, topP: .9, rep: 1.15, recent: recent.slice(-48), show: 5 }); if (end.has(ch.id)) break; out.push(tok.piece(ch.id)); recent.push(ch.id); lg = model.step(ch.id, null); }
  console.log(`\nQ: ${q}\nA: ${out.join('').trim()}\n(${(out.length / ((Date.now() - t0) / 1000)).toFixed(1)} tok/s on the runner)`); }
