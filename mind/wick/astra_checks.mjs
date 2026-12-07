// Astra's two checks, run on Wick's real worker code (from the page) with his real brain. Nothing is edited.
// Usage: node astra_checks.mjs page.html
import fs from 'fs';
const src = fs.readFileSync(process.argv[2], 'utf8');
const a = src.lastIndexOf('(function (root) {', src.indexOf('class Tokenizer')), wStart = src.indexOf('(function (self) {', a), wEnd = src.indexOf('})(self);', wStart) + 9;
const SYSTEM = src.match(/const MIND_SYSTEM = '([^']*)'/)[1];
let listener = null; const self = { postMessage: m => listener && listener(m) };
new Function('self', 'module', src.slice(a, wEnd).replace(/\}\)\(typeof self !== 'undefined' \? self : this\);/, '})(self);'))(self, undefined);
const send = m => self.onmessage({ data: m });
function talk(msg, pre) { return new Promise(ok => { const seen = []; let reply = '', carried = 0, inYou = false;
  listener = m => { if (m.ev === 'saw') seen.push(m.t); if (m.ev === 'token') reply += m.piece; if (m.ev === 'carried') carried = m.n; if (m.ev === 'toolong') ok({ toolong: m }); if (m.ev === 'done') ok({ reply: reply.trim(), seen: seen.join(''), carried }); };
  send({ cmd: 'say', text: msg, pre }); }); }
const ready = () => new Promise(ok => { listener = m => { if (m.ev === 'ready') ok(); if (m.ev === 'error') { console.log('ERROR', m.msg); process.exit(1); } }; send({ cmd: 'load', system: SYSTEM }); });
const fresh = () => new Promise(ok => { listener = m => { if (m.ev === 'fresh') ok(); }; send({ cmd: 'fresh' }); });
await ready(); console.log('loaded Wick');
// 1. delivery
const filler = 'Today I cleaned the whole workbench, sorted the screws into the little drawers, swept the sawdust, oiled the vise, hung the clamps back on the wall, labelled the paint cans, and lined up all the toy trucks by size so the shelf finally looks tidy again after a very long week of projects. ';
let long = filler; while (long.length < 392) long += 'Everything has a place now. '; long += 'What color was the truck I put on the bench?';
const r1 = await talk(long, ['(Earlier, on Dec 6, they told you: "I keep my red truck on the bench")', '(They sound happy. Be warm.)']);
console.log('\n1. DELIVERY  message chars', long.length, '| ends with the question at the worker:', r1.seen.trimEnd().endsWith('What color was the truck I put on the bench?<|im_end|>\n<|im_start|>assistant'.trimEnd()) || r1.seen.includes('What color was the truck I put on the bench?<|im_end|>'), '| memory kept:', r1.seen.includes('red truck'), '| hint kept:', r1.seen.includes('Be warm'));
console.log('   tail as read:', JSON.stringify(r1.seen.slice(-90)), '\n   reply:', r1.reply);
const huge = filler.repeat(14) + 'Did you get all that?'; const r1b = await talk(huge, []); console.log('   very long message:', r1b.toolong ? `refused whole (${r1b.toolong.n} tokens, room ${r1b.toolong.max})` : 'accepted');
// 2. conversation
const runs = [['blue', 'bench', 'red', 'drawer'], ['red', 'bench', 'blue', 'drawer'], ['green', 'shelf', 'yellow', 'box']];
for (const reset of [false, true]) for (const [c1, p1, c2, p2] of runs) for (let n = 0; n < 2; n++) {
  await fresh(); const a1 = await talk(`I put the ${c1} truck on the ${p1} and the ${c2} one in the ${p2}.`, []);
  const a2 = await talk(`Which one is in the ${p2}?`, []); if (reset) send({ cmd: 'full' }); const a3 = await talk('Where did I put the other one?', []);
  const ok2 = new RegExp(c2, 'i').test(a2.reply) && !new RegExp(c1, 'i').test(a2.reply), ok3 = new RegExp(p1, 'i').test(a3.reply);
  console.log(`\n2. CONVERSATION ${reset ? 'with a reset before the last question' : 'fresh chat'} · ${c1} on the ${p1}, ${c2} in the ${p2} · try ${n + 1}${reset ? ` · carried ${a3.carried} exchanges` : ''}`);
  console.log(`   told    → ${a1.reply}\n   which?  → ${a2.reply}   [${ok2 ? 'PASS' : 'miss'}: ${c2}]\n   other?  → ${a3.reply}   [${ok3 ? 'PASS' : 'miss'}: ${p1}]`); }
