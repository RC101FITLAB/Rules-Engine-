/* Rules Engine mind: a small language model run entirely in JavaScript, written so every step can be shown.
   Model: Wick (RC-101/wick), SmolLM2-360M-Instruct (Hugging Face, Apache-2.0) fine-tuned: a Llama-style transformer, 32 layers, 960 wide, 15 attention heads sharing 5 key/value heads. (Earlier versions ran SmolLM2-135M: 30 layers, 576 wide, 9 heads.)
   Weights arrive as safetensors (bf16) and are squeezed to 8-bit integers per row as they stream in (about 135 MB in memory).
   Works in a Web Worker (the browser) and in Node (the tests). No libraries. */
(function (root) {
'use strict';

/* ---------------- tokenizer: byte-level BPE, read from the model's own tokenizer.json ---------------- */
function bytesToUnicode() {   // GPT-2's printable stand-ins for all 256 bytes
  const bs = []; for (let i = 33; i <= 126; i++) bs.push(i); for (let i = 161; i <= 172; i++) bs.push(i); for (let i = 174; i <= 255; i++) bs.push(i);
  const cs = bs.slice(); let n = 0; for (let b = 0; b < 256; b++) if (!bs.includes(b)) { bs.push(b); cs.push(256 + n); n++; }
  const enc = new Array(256), dec = new Map(); bs.forEach((b, i) => { enc[b] = String.fromCharCode(cs[i]); dec.set(String.fromCharCode(cs[i]), b); }); return { enc, dec };
}
const PRE = /'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+/gu;
class Tokenizer {
  constructor(json) {
    const t = typeof json === 'string' ? JSON.parse(json) : json, m = t.model;
    this.vocab = m.vocab; this.inv = []; for (const k in this.vocab) this.inv[this.vocab[k]] = k;
    this.ranks = new Map(); (m.merges || []).forEach((mg, i) => this.ranks.set(Array.isArray(mg) ? mg.join(' ') : mg, i));
    this.special = new Map(); for (const a of t.added_tokens || []) { this.special.set(a.content, a.id); this.inv[a.id] = a.content; }
    const pre = JSON.stringify(t.pre_tokenizer || {}); this.digits = /"Digits"/.test(pre) && /"individual_digits":\s*true/.test(pre);
    this.b2u = bytesToUnicode(); this.cache = new Map(); this.te = new TextEncoder(); this.td = new TextDecoder();
    const sp = [...this.special.keys()].sort((a, b) => b.length - a.length).map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    this.splitRe = sp.length ? new RegExp('(' + sp.join('|') + ')') : null;
  }
  bpe(word) {
    if (this.cache.has(word)) return this.cache.get(word);
    let parts = Array.from(word);
    while (parts.length > 1) { let best = -1, rank = Infinity;
      for (let i = 0; i < parts.length - 1; i++) { const r = this.ranks.get(parts[i] + ' ' + parts[i + 1]); if (r !== undefined && r < rank) { rank = r; best = i; } }
      if (best < 0) break; parts.splice(best, 2, parts[best] + parts[best + 1]); }
    const ids = parts.map(p => this.vocab[p]); this.cache.set(word, ids); return ids;
  }
  encode(text) {
    const out = [], chunks = this.splitRe ? text.split(this.splitRe) : [text];
    for (const ch of chunks) { if (!ch) continue; if (this.special.has(ch)) { out.push(this.special.get(ch)); continue; }
      let pieces = ch.match(PRE) || [];
      if (this.digits) pieces = pieces.flatMap(p => p.split(/(\p{N})/u).filter(Boolean));
      for (const p of pieces) { const u = Array.from(this.te.encode(p), b => this.b2u.enc[b]).join(''); for (const id of this.bpe(u)) if (id !== undefined) out.push(id); } }
    return out;
  }
  decode(ids) { const bytes = []; let s = '';
    const flush = () => { if (bytes.length) { s += this.td.decode(new Uint8Array(bytes)); bytes.length = 0; } };
    for (const id of ids) { const t = this.inv[id]; if (t == null) continue; if (this.special.has(t)) { flush(); s += t; continue; } for (const ch of t) { const b = this.b2u.dec.get(ch); if (b !== undefined) bytes.push(b); } }
    flush(); return s; }
  piece(id) { const t = this.inv[id]; if (t == null) return ''; if (this.special.has(t)) return t; const b = []; for (const ch of t) { const v = this.b2u.dec.get(ch); if (v !== undefined) b.push(v); } return this.td.decode(new Uint8Array(b)); }
}

/* ---------------- weights: stream a .safetensors file, converting as it arrives ---------------- */
const f32 = new Float32Array(1), u32 = new Uint32Array(f32.buffer);
function toF32(bytes, dtype) {   // raw tensor bytes to Float32Array
  if (dtype === 'F32') return new Float32Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
  const n = bytes.byteLength >> 1, out = new Float32Array(n), u16 = new Uint16Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
  if (dtype === 'BF16') { const o32 = new Uint32Array(out.buffer); for (let i = 0; i < n; i++) o32[i] = u16[i] << 16; return out; }
  if (dtype === 'F16') { for (let i = 0; i < n; i++) { const h = u16[i], s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, f = h & 1023; out[i] = e === 0 ? s * f * 5.960464477539063e-8 : e === 31 ? (f ? NaN : s * Infinity) : s * Math.pow(2, e - 15) * (1 + f / 1024); } return out; }
  throw new Error('dtype ' + dtype);
}
function quantRows(w, rows, cols) {   // one int8 scale per output row
  const q = new Int8Array(rows * cols), sc = new Float32Array(rows);
  for (let r = 0; r < rows; r++) { let m = 0; const o = r * cols; for (let i = 0; i < cols; i++) { const a = Math.abs(w[o + i]); if (a > m) m = a; }
    const s = m / 127 || 1e-8; sc[r] = s; const inv = 1 / s; for (let i = 0; i < cols; i++) q[o + i] = Math.round(w[o + i] * inv); }
  return { q, sc, rows, cols };
}
class WeightStream {   // feed(chunk) repeatedly; tensors land in this.t as {q,sc,rows,cols} (matrices) or Float32Array (vectors)
  constructor(onProgress) { this.buf = new Uint8Array(0); this.state = 0; this.t = {}; this.got = 0; this.onProgress = onProgress; }
  feed(chunk) {
    this.got += chunk.byteLength;
    if (this.state < 2) { const b = new Uint8Array(this.buf.length + chunk.byteLength); b.set(this.buf); b.set(chunk, this.buf.length); this.buf = b;
      if (this.state === 0 && this.buf.length >= 8) { this.hlen = Number(new DataView(this.buf.buffer).getBigUint64(0, true)); this.state = 1; }
      if (this.state === 1 && this.buf.length >= 8 + this.hlen) { const head = JSON.parse(new TextDecoder().decode(this.buf.subarray(8, 8 + this.hlen)));
        this.list = Object.entries(head).filter(([k]) => k !== '__metadata__').map(([k, v]) => ({ name: k, ...v })).sort((a, b) => a.data_offsets[0] - b.data_offsets[0]);
        this.total = 8 + this.hlen + Math.max(...this.list.map(x => x.data_offsets[1])); this.k = 0; this.pos = 0; this.cur = null; this.state = 2;
        const rest = this.buf.subarray(8 + this.hlen); this.buf = null; if (rest.byteLength) this.data(rest); }
    } else this.data(chunk);
    if (this.onProgress && this.total) this.onProgress(this.got / this.total);
  }
  data(chunk) {   // chunk continues the data region at this.pos
    let off = 0;
    while (off < chunk.byteLength && this.k < this.list.length) {
      const T = this.list[this.k], [a, b] = T.data_offsets;
      if (this.pos < a) { const skip = Math.min(a - this.pos, chunk.byteLength - off); off += skip; this.pos += skip; continue; }
      if (!this.cur) this.cur = { bytes: new Uint8Array(b - a), n: 0 };
      const take = Math.min(b - this.pos, chunk.byteLength - off); this.cur.bytes.set(chunk.subarray(off, off + take), this.cur.n); this.cur.n += take; off += take; this.pos += take;
      if (this.pos === b) { this.finish(T, this.cur.bytes); this.cur = null; this.k++; }
    }
  }
  finish(T, bytes) { const w = toF32(bytes, T.dtype); this.t[T.name] = T.shape.length === 2 ? quantRows(w, T.shape[0], T.shape[1]) : w; }
  done() { return this.k === (this.list || []).length && this.state === 2; }
}

/* ---------------- the model ---------------- */
function matvec(M, x, out) {   // out = M x, int8 rows
  const { q, sc, rows, cols } = M;
  for (let r = 0; r < rows; r++) { let s0 = 0, s1 = 0, s2 = 0, s3 = 0, o = r * cols, i = 0;
    for (; i + 3 < cols; i += 4, o += 4) { s0 += q[o] * x[i]; s1 += q[o + 1] * x[i + 1]; s2 += q[o + 2] * x[i + 2]; s3 += q[o + 3] * x[i + 3]; }
    for (; i < cols; i++, o++) s0 += q[o] * x[i];
    out[r] = (s0 + s1 + s2 + s3) * sc[r]; }
  return out;
}
function rmsnorm(x, w, eps, out) { let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; const k = 1 / Math.sqrt(s / x.length + eps); for (let i = 0; i < x.length; i++) out[i] = x[i] * k * w[i]; return out; }

class Model {
  constructor(cfg, tensors, maxT = 1024) {
    const c = this.c = { dim: cfg.hidden_size, L: cfg.num_hidden_layers, H: cfg.num_attention_heads, KV: cfg.num_key_value_heads, ff: cfg.intermediate_size, V: cfg.vocab_size, eps: cfg.rms_norm_eps || 1e-5, theta: cfg.rope_theta || 10000 };
    c.hd = c.dim / c.H; c.kvd = c.KV * c.hd; this.maxT = maxT; const T = n => { const v = tensors[n]; if (!v) throw new Error('missing ' + n); return v; };
    this.emb = T('model.embed_tokens.weight'); this.head = tensors['lm_head.weight'] || this.emb; this.normF = T('model.norm.weight');
    this.layers = []; for (let l = 0; l < c.L; l++) { const p = `model.layers.${l}.`;
      this.layers.push({ n1: T(p + 'input_layernorm.weight'), n2: T(p + 'post_attention_layernorm.weight'), q: T(p + 'self_attn.q_proj.weight'), k: T(p + 'self_attn.k_proj.weight'), v: T(p + 'self_attn.v_proj.weight'), o: T(p + 'self_attn.o_proj.weight'),
        g: T(p + 'mlp.gate_proj.weight'), u: T(p + 'mlp.up_proj.weight'), d: T(p + 'mlp.down_proj.weight'), K: new Float32Array(maxT * c.kvd), Vc: new Float32Array(maxT * c.kvd) }); }
    const half = c.hd / 2; this.invf = new Float32Array(half); for (let i = 0; i < half; i++) this.invf[i] = 1 / Math.pow(c.theta, (2 * i) / c.hd);
    this.x = new Float32Array(c.dim); this.xb = new Float32Array(c.dim); this.qv = new Float32Array(c.dim); this.kv = new Float32Array(c.kvd); this.vv = new Float32Array(c.kvd);
    this.att = new Float32Array(c.dim); this.ao = new Float32Array(c.dim); this.hg = new Float32Array(c.ff); this.hu = new Float32Array(c.ff); this.mo = new Float32Array(c.dim);
    this.sc = new Float32Array(maxT); this.logits = new Float32Array(c.V); this.pos = 0;
  }
  reset() { this.pos = 0; }
  rope(v, heads, pos) { const hd = this.c.hd, half = hd / 2; for (let h = 0; h < heads; h++) { const o = h * hd; for (let i = 0; i < half; i++) { const a = pos * this.invf[i], cs = Math.cos(a), sn = Math.sin(a), x1 = v[o + i], x2 = v[o + i + half]; v[o + i] = x1 * cs - x2 * sn; v[o + i + half] = x2 * cs + x1 * sn; } } }
  /* one token through the whole network. tap (optional) receives what each layer did, for the field to show */
  step(token, tap) {
    const c = this.c, x = this.x, pos = this.pos; if (pos >= this.maxT) throw new Error('context full');
    { const E = this.emb, o = token * c.dim, s = E.sc[token]; for (let i = 0; i < c.dim; i++) x[i] = E.q[o + i] * s; }
    for (let l = 0; l < c.L; l++) { const Ly = this.layers[l];
      rmsnorm(x, Ly.n1, c.eps, this.xb); matvec(Ly.q, this.xb, this.qv); matvec(Ly.k, this.xb, this.kv); matvec(Ly.v, this.xb, this.vv);
      this.rope(this.qv, c.H, pos); this.rope(this.kv, c.KV, pos); Ly.K.set(this.kv, pos * c.kvd); Ly.Vc.set(this.vv, pos * c.kvd);
      const grp = c.H / c.KV, scale = 1 / Math.sqrt(c.hd), heads = tap ? [] : null;
      for (let h = 0; h < c.H; h++) { const kh = (h / grp) | 0, qo = h * c.hd, ko = kh * c.hd; let mx = -Infinity;
        for (let t = 0; t <= pos; t++) { let s = 0; const kb = t * c.kvd + ko; for (let i = 0; i < c.hd; i++) s += this.qv[qo + i] * Ly.K[kb + i]; s *= scale; this.sc[t] = s; if (s > mx) mx = s; }
        let sum = 0; for (let t = 0; t <= pos; t++) { this.sc[t] = Math.exp(this.sc[t] - mx); sum += this.sc[t]; }
        for (let i = 0; i < c.hd; i++) this.att[qo + i] = 0; let best = 0, bw = 0;
        for (let t = 0; t <= pos; t++) { const w = this.sc[t] / sum; if (w > bw) { bw = w; best = t; } const vb = t * c.kvd + ko; for (let i = 0; i < c.hd; i++) this.att[qo + i] += w * Ly.Vc[vb + i]; }
        if (heads) heads.push(best, bw); }
      matvec(Ly.o, this.att, this.ao); for (let i = 0; i < c.dim; i++) x[i] += this.ao[i];
      rmsnorm(x, Ly.n2, c.eps, this.xb); matvec(Ly.g, this.xb, this.hg); matvec(Ly.u, this.xb, this.hu);
      let fired = 0; for (let i = 0; i < c.ff; i++) { const g = this.hg[i], sg = g / (1 + Math.exp(-g)); if (sg > .5) fired++; this.hg[i] = sg * this.hu[i]; }
      matvec(Ly.d, this.hg, this.mo); for (let i = 0; i < c.dim; i++) x[i] += this.mo[i];
      if (tap) tap(l, x, heads, fired / c.ff);
    }
    rmsnorm(x, this.normF, c.eps, this.xb); matvec(this.head, this.xb, this.logits); this.pos++;
    return this.logits;
  }
}
/* pick the next token. Returns the choice and the real top candidates with their probabilities (what the field shows) */
function choose(logits, { temperature = 0, topK = 40, topP = .9, rep = 1.1, recent = [], show = 8, rnd = Math.random } = {}) {
  const V = logits.length, l = logits;
  if (rep !== 1) for (const id of new Set(recent)) l[id] = l[id] > 0 ? l[id] / rep : l[id] * rep;
  const all = new Uint32Array(V); for (let i = 0; i < V; i++) all[i] = i; const idx = Array.from(all.sort((a, b) => l[b] - l[a]).subarray(0, topK));
  const T = temperature > 0 ? temperature : 1, mx = l[idx[0]]; let sum = 0; const p = idx.map(i => { const e = Math.exp((l[i] - mx) / T); sum += e; return e; }); for (let i = 0; i < p.length; i++) p[i] /= sum;
  const cands = idx.slice(0, show).map((id, k) => ({ id, p: p[k] }));
  if (!(temperature > 0)) return { id: idx[0], cands };
  let cut = 0, acc = 0; while (cut < p.length && acc < topP) acc += p[cut++]; let r = rnd() * acc; for (let k = 0; k < cut; k++) { r -= p[k]; if (r <= 0) return { id: idx[k], cands }; }
  return { id: idx[0], cands };
}

const Mind = { Tokenizer, WeightStream, Model, choose, chatPrompt: (system, turns) => (system ? `<|im_start|>system\n${system}<|im_end|>\n` : '') + turns.map(([r, t]) => `<|im_start|>${r}\n${t}<|im_end|>\n`).join('') + '<|im_start|>assistant\n' };
if (typeof module !== 'undefined' && module.exports) module.exports = Mind; else root.Mind = Mind;
})(typeof self !== 'undefined' ? self : this);
