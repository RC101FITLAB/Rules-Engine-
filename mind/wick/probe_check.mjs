// Checks the lesson's brain probe (Rules Engine v3.82) on the real Wick weights, through the page's own engine:
// one word run through with model.spy set, one neuron and every layer recorded, then the memory position put back.
// Passes only if the next real step after the probe gives exactly the same numbers as if the probe never happened.
import fs from 'fs';
const [ui, BASE] = process.argv.slice(2), src = fs.readFileSync(ui, 'utf8');
const a = src.lastIndexOf('(function (root) {', src.indexOf('class Tokenizer')), endTxt = "})(typeof self !== 'undefined' ? self : this);", b = src.indexOf(endTxt, a) + endTxt.length;
const module = { exports: {} }; new Function('module', 'self', src.slice(a, b))(module, {}); const Mind = module.exports;
const get = async n => { const r = await fetch(BASE + n); if (!r.ok) throw new Error(n + ' ' + r.status); return r; };
const cfg = await (await get('config.json')).json(); const tok = new Mind.Tokenizer(await (await get('tokenizer.json')).text());
const res = await get('model.safetensors'); const ws = new Mind.WeightStream(), rd = res.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; ws.feed(value); }
const model = new Mind.Model(cfg, ws.t, 1024); console.log('model', BASE, 'layers', model.c.L, 'dim', model.c.dim, 'ff', model.c.ff);
const prompt = tok.encode(Mind.chatPrompt('You are Wick.', [['user', 'Tell me about animals.']])), X = tok.encode(' The')[0];
const feed = () => { model.reset(); for (const id of prompt) model.step(id, null); };
feed(); const clean = Float32Array.from(model.step(X, null));
feed(); const keep = model.pos, ids = tok.encode(' cat'); model.spy = { l: 15 }; let lg; const t0 = Date.now();
try { for (const id of ids) lg = model.step(id, () => {}); } finally { model.pos = keep; } const S = model.spy; model.spy = null; const ms = Date.now() - t0;
const top = Array.from(Mind.topN(lg, 5)); let mx = -Infinity; for (const v of lg) if (v > mx) mx = v; let Z = 0; for (const v of lg) Z += Math.exp(v - mx);
console.log('pieces', ids.map(i => JSON.stringify(tok.piece(i))).join(' '), 'ids', ids.join(' '), `(${ms} ms)`);
console.log('embedding first 16', S.emb.map(v => v.toFixed(4)).join(' '));
console.log(`layer ${S.l + 1}: loudest neuron ${S.j} of ${model.c.ff}: gate ${S.gj.toFixed(3)} squashed ${(S.gj / (1 + Math.exp(-S.gj))).toFixed(3)} up ${S.uj.toFixed(3)} out ${S.out.toFixed(3)} (check: ${((S.gj / (1 + Math.exp(-S.gj))) * S.uj).toFixed(3)})`);
console.log('first 8 gate weights', S.w.map(v => v.toFixed(4)).join(' '), '| first 8 inputs', S.xin.map(v => v.toFixed(3)).join(' '));
console.log('fired per layer (%)', S.fl.map(v => (v * 100).toFixed(0)).join(' '), '| layers:', S.fl.length);
console.log('next after " cat":', top.map(i => `${JSON.stringify(tok.piece(i))} ${(Math.exp(lg[i] - mx) / Z * 100).toFixed(1)}%`).join(', '));
const after = model.step(X, null); let d = 0; for (let i = 0; i < after.length; i++) d = Math.max(d, Math.abs(after[i] - clean[i]));
console.log('memory put back: next step differs from the no-probe run by at most', d, d === 0 ? 'PASS' : 'FAIL'); if (d !== 0) process.exit(1);
