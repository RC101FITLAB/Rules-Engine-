/* WICk's core program and emitter, for anywhere outside Rules Engine's own field (Inner Brain, Mini-Me, standalone pages).
   Owner: the Rules Engine build chat. Rules Engine draws her real core in its field (class WickCore, ui.js); this module draws the
   same thing anywhere else, so she looks like herself everywhere:
   - the emitter: exactly Rules Engine's WickEmitter (cone, haze, horizontal flare, white-hot core), the same at any size;
   - the core program: a small patch of code cells riding just under the emitter, a beat behind it, drifting a little, its edge a
     soft upright oval that breathes, with short drips below; each cell belongs to one of her parts: script ice, brain rose, hand
     amber; a cell fires only when you tell it something real ran (fire / call), signals run between cells on calls;
   - the projector clock: a ring of 8 cells at the top of the core turning at the take's frame rate cranked down 8:1, each frame
     sending a faint signal up into the emitter; a flash() lights the whole ring and sends a bright frame (her cuts and glitches).
   Usage:
     import { WickLook } from '.../mind/wickcore/wickcore.mjs';
     const look = new WickLook({ text: 'your real source or her function names' });
     each frame: look.draw(ctx, emitterX, emitterY, { cell: 2.2, t: seconds, fps: 0..30, coneTop: y or null, V: 1 });
     when something of hers really runs: look.fire('script' | 'brain' | 'hand') or look.fire(name) ; look.call(a, b) ; look.flash()
   Version 1.0.0 (2026-12-11). */
export const WICK_COLORS = { script: [159, 214, 236], brain: [236, 150, 170], hand: [255, 200, 130], base: [86, 118, 134] };
export function WickEmitter(g, ex, ey, core, V, t, coneTop, coneW) { g.save(); g.globalCompositeOperation = 'lighter'; core = Math.max(1.2, core);
  if (coneTop != null && coneTop < ey - 4) { const cone = g.createLinearGradient(ex, ey, ex, coneTop); cone.addColorStop(0, `rgba(150,215,245,${.12 * V})`); cone.addColorStop(1, 'rgba(127,196,224,0)'); g.fillStyle = cone; g.beginPath(); g.moveTo(ex - 1, ey); g.lineTo(ex - coneW, coneTop); g.lineTo(ex + coneW, coneTop); g.lineTo(ex + 1, ey); g.fill(); }
  const haze = g.createRadialGradient(ex, ey, 0, ex, ey, core * 4.5); haze.addColorStop(0, `rgba(200,238,255,${.4 * V})`); haze.addColorStop(.4, `rgba(127,196,224,${.13 * V})`); haze.addColorStop(1, 'rgba(127,196,224,0)'); g.fillStyle = haze; g.beginPath(); g.arc(ex, ey, core * 4.5, 0, 6.283); g.fill();
  const fw = Math.max(9, core * (7 + 2 * Math.sin(t * 2.3))), fl = g.createLinearGradient(ex - fw, ey, ex + fw, ey); fl.addColorStop(0, 'rgba(127,196,224,0)'); fl.addColorStop(.5, `rgba(200,238,255,${.22 * V})`); fl.addColorStop(1, 'rgba(127,196,224,0)'); g.fillStyle = fl; g.fillRect(ex - fw, ey - .5, fw * 2, 1);
  g.fillStyle = `rgba(235,250,255,${.8 * V})`; g.beginPath(); g.arc(ex, ey, Math.max(1, core * .6), 0, 6.283); g.fill(); g.restore(); }
const h32 = n => { n = (n ^ 61) ^ (n >>> 16); n = (n + (n << 3)) | 0; n ^= n >>> 4; n = Math.imul(n, 0x27d4eb2d); n ^= n >>> 15; return n >>> 0; };
export class WickLook {
  constructor(opt = {}) { this.cols = opt.cols || 7; this.rows = opt.rows || 9; const txt = String(opt.text || 'Hologram.show WickCore.step TalkLink.say Model.step Tokenizer.encode MemBank.add EmojiMaker.draw Hologram.cmd Hologram.tag ZoomLab.rip').replace(/\s+/g, '');
    this.glyph = []; this.part = []; this.act = []; this.col = []; const N = (this.cols + 2) * (this.rows + 4); for (let i = 0; i < N; i++) { this.glyph.push(txt[(h32(i * 13 + 7)) % txt.length] || '·'); this.act.push(0); this.col.push(WICK_COLORS.script); const p = i % 9; this.part.push(p < 5 ? 'script' : p < 8 ? 'brain' : 'hand'); }
    this.sigs = []; this.anc = null; this.crank = 0; this.blade = 0; this.frameT = 0; this.flashT = -1e9; this.last = 0; }
  /* something of hers really ran: a cell of that part fires */
  fire(what = 'script', k = .8) { const part = WICK_COLORS[what] ? what : /brain|token|model|mem|talk|think|word/i.test(what) ? 'brain' : /hand|draw|emoji|paint/i.test(what) ? 'hand' : 'script'; const L = []; this.cells && this.cells.forEach((c, n) => { if (this.part[c] === part) L.push(c); }); if (!L.length) return; const i = L[(Math.random() * L.length) | 0]; this.act[i] = Math.min(1.5, this.act[i] + k); this.col[i] = WICK_COLORS[part]; return i; }
  call(a, b) { const A = this.fire(a, .6), B = this.fire(b, .6); if (A != null && B != null && A !== B) this.sigs.push({ a: A, b: B, t: 0 }); }
  flash() { this.flashT = performance.now(); }
  draw(g, ex, ey, o = {}) { const now = performance.now(), t = o.t != null ? o.t : now / 1000, cell = o.cell || 2.4, V = o.V == null ? 1 : o.V, cw = cell, ch = cell * 1.45, cols = this.cols, rows = this.rows, W = cols + 2;
    const dt = Math.min(.1, (now - (this.last || now)) / 1000); this.last = now; for (let i = 0; i < this.act.length; i++) this.act[i] *= Math.pow(.18, dt);
    /* it follows the emitter a beat behind and drifts a little on its own */
    const hm = { x: ex, y: ey + ch * 2.2 }; if (!this.anc || Math.hypot(hm.x - this.anc.x, hm.y - this.anc.y) > 400) this.anc = { ...hm }; const A = this.anc, k = 1 - Math.pow(.02, dt); A.x += (hm.x - A.x) * k; A.y += (hm.y - A.y) * k;
    const wx = A.x + Math.sin(now / 2300) * cw * 1.2, wy = A.y + Math.sin(now / 3100 + 1) * ch * .4, ph = Math.floor(now / 2600), x0 = wx - (cols * cw) / 2, y0 = wy;
    /* the patch: a soft upright oval whose edge breathes, and short drips below */
    const cells = []; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const dx = (c - (cols - 1) / 2) / (cols / 2 + .25), dy = (r - (rows - 1) / 2) / (rows / 2), edge = .82 + .3 * ((h32(c * 31 + r * 17 + ph * 101) % 1000) / 1000); if (dx * dx + dy * dy < edge * edge) cells.push(r * W + c); }
    for (let c = 0; c < cols; c++) { const hh = h32(c * 53 + ph * 7 + 11), len = (hh % 7) < 3 ? 0 : 1 + (hh >> 4) % 2; for (let q = 0; q < len; q++) cells.push((rows + q) * W + c); }
    this.cells = cells; const pos = i => ({ x: x0 + (i % W) * cw + cw / 2, y: y0 + Math.floor(i / W) * ch + ch / 2 });
    g.save(); g.font = `${Math.max(5, ch * .95).toFixed(1)}px ui-monospace, Menlo, monospace`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const i of cells) { const p = pos(i), a = this.act[i], b = WICK_COLORS.base, c = a > .02 ? this.col[i] : b, al = (.32 + Math.min(1, a) * .68) * V;
      if (a > .05) { g.globalCompositeOperation = 'lighter'; g.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${(Math.min(1, a) * .35 * V).toFixed(3)})`; g.fillRect(p.x - cw / 2, p.y - ch / 2, cw, ch); g.globalCompositeOperation = 'source-over'; }
      g.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${al.toFixed(3)})`; g.fillText(this.glyph[i], p.x, p.y); }
    /* signals between her parts when one calls another */
    g.globalCompositeOperation = 'lighter'; for (const S of this.sigs) { S.t += dt * 4; const A2 = pos(S.a), B2 = pos(S.b), f = Math.min(1, S.t); g.strokeStyle = `rgba(232,244,255,${(.7 * (1 - Math.max(0, S.t - 1))).toFixed(3)})`; g.lineWidth = Math.max(.6, cw * .28); g.beginPath(); g.moveTo(A2.x, A2.y); g.lineTo(A2.x + (B2.x - A2.x) * f, A2.y + (B2.y - A2.y) * f); g.stroke(); } this.sigs = this.sigs.filter(S => S.t < 2);
    /* the projector clock: 8 cells round the top-centre cell turning at the take's frame rate, cranked 8:1; each frame goes up into the emitter */
    const fps = o.fps || 0; this.crank += (fps / 8 - this.crank) * Math.min(1, dt * 5); const flash = now - this.flashT < 260;
    if (this.crank > .15 || flash) { if (now - this.frameT > 1000 / Math.max(.15, this.crank)) { this.frameT = now; this.blade = (this.blade + 1) % 8; this.beam = 1; }
      const cr = 1, cc = cols >> 1, ring = [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];
      ring.forEach(([dr, dc], q) => { const r = cr + dr, c = cc + dc; if (r < 0 || c < 0 || c >= cols) return; const p = pos(r * W + c), on = q === this.blade || flash, ghost = (q + 4) % 8 === this.blade, cc2 = flash ? WICK_COLORS.hand : WICK_COLORS.script, al = on ? (flash ? .9 : .6) : ghost ? .25 : 0; if (al) { g.fillStyle = `rgba(${cc2[0]},${cc2[1]},${cc2[2]},${(al * V).toFixed(3)})`; g.fillRect(p.x - cw / 2, p.y - ch / 2, cw, ch); } });
      this.beam = (this.beam || 0) * Math.pow(.02, dt); const p = pos(cr * W + cc), bA = (flash ? .5 : .16) * Math.max(this.beam, flash ? 1 : 0) * V; if (bA > .01) { g.strokeStyle = flash ? `rgba(255,240,210,${bA.toFixed(3)})` : `rgba(232,244,255,${bA.toFixed(3)})`; g.lineWidth = Math.max(.5, cw * .25); g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(ex, ey - 2); g.stroke(); } }
    g.restore();
    WickEmitter(g, ex, ey, o.core || Math.max(1.6, cell * .9), V, t, o.coneTop, o.coneW); }
}
