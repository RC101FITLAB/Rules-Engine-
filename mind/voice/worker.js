// Wick's voice relay (a Cloudflare Worker). Rules Engine sends the words; this asks fal's Gemini TTS (voice Leda, Elena's approved
// style) and hands the audio straight back. The fal key lives only here, as the secret FAL_KEY; the page never sees it.
// Limits: only Rules Engine's own pages, at most 280 characters a line, and (if a KV namespace is bound as WICK_KV) at most
// DAILY_CAP lines a day (default 150). Nothing is stored except that day's count.
const ORIGINS = ['https://rc101fitlab.github.io'];
const ENDPOINT = 'https://fal.run/google/gemini-3.8-flash-tts';
const STYLE = 'Speak as a young adult woman in her mid-twenties sharing a workbench with a close friend. Intimate conversational volume, light and bright, with a little mischief. Keep the shifts small and human. Let the meaning of the line set the pace.';

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin') || '';
    const cors = { 'Access-Control-Allow-Origin': ORIGINS.includes(origin) ? origin : ORIGINS[0], 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    const no = (code, msg) => new Response(JSON.stringify({ error: msg }), { status: code, headers: { ...cors, 'Content-Type': 'application/json' } });
    if (req.method === 'GET') return no(200, 'Wick voice relay is running. ' + (env.FAL_KEY ? 'Key is set.' : 'FAL_KEY is missing.') + (env.WICK_KV ? ' Daily cap is on.' : ' No daily cap (bind WICK_KV to add one).'));
    if (req.method !== 'POST') return no(405, 'POST only');
    if (!ORIGINS.includes(origin)) return no(403, 'Only Rules Engine can use this voice');
    if (!env.FAL_KEY) return no(500, 'FAL_KEY is not set');
    let body; try { body = await req.json(); } catch (e) { return no(400, 'Send JSON: {"text": "..."}'); }
    const text = String(body.text || '').trim();
    if (!text) return no(400, 'No words'); if (text.length > 280) return no(413, 'Too long (280 characters at most)');
    if (env.WICK_KV) {
      const day = new Date().toISOString().slice(0, 10), key = 'count:' + day, n = parseInt(await env.WICK_KV.get(key) || '0', 10), cap = parseInt(env.DAILY_CAP || '150', 10);
      if (n >= cap) return no(429, 'Wick has used today’s voice allowance');
      await env.WICK_KV.put(key, String(n + 1), { expirationTtl: 172800 });
    }
    const r = await fetch(ENDPOINT, { method: 'POST', headers: { 'Authorization': 'Key ' + env.FAL_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ voice: 'Leda', prompt: text, style_instructions: STYLE }) });
    if (!r.ok) return no(502, 'The voice service said ' + r.status + ': ' + (await r.text()).slice(0, 200));
    const j = await r.json(), find = o => { if (!o || typeof o !== 'object') return null; if (typeof o.url === 'string' && /^https:/.test(o.url)) return o.url; for (const k in o) { const u = find(o[k]); if (u) return u; } return null; };
    const url = find(j.audio) || find(j); if (!url) return no(502, 'No audio came back');
    const a = await fetch(url); if (!a.ok) return no(502, 'Could not fetch the audio');
    return new Response(a.body, { headers: { ...cors, 'Content-Type': a.headers.get('Content-Type') || 'audio/wav', 'Cache-Control': 'no-store', 'X-Wick-Voice': 'fal google/gemini-3.8-flash-tts Leda' } });
  }
};
