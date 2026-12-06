# Wick's emoji: a tiny word-conditioned diffusion model (32x32 colour), small enough to run on a phone in the browser.
# It learns to remove noise from emoji pictures, guided by the words of each emoji's name; drawing a new emoji is starting from pure noise
# and removing it a step at a time while steering toward the words asked for. Each step is a real picture, which is what the field shows.
# Words: the mean of learned word vectors (unknown words are skipped). One in eight training examples gets no words, which lets the
# sampler push away from "any emoji" toward the words asked for (classifier-free guidance).
# Usage: python train.py data.npz data.json OUTDIR [minutes] [--smoke]
import sys, os, json, math, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(os.cpu_count() or 2)
D = 128   # word vector and time embedding size

class Res(nn.Module):
    def __init__(s, a, b):
        super().__init__(); s.n1 = nn.GroupNorm(8, a); s.c1 = nn.Conv2d(a, b, 3, padding=1); s.e = nn.Linear(D, b * 2); s.n2 = nn.GroupNorm(8, b); s.c2 = nn.Conv2d(b, b, 3, padding=1); s.sk = nn.Conv2d(a, b, 1) if a != b else nn.Identity()
    def forward(s, x, e):
        h = s.c1(F.silu(s.n1(x))); sc, sh = s.e(e)[:, :, None, None].chunk(2, 1); h = s.n2(h) * (1 + sc) + sh; return s.sk(x) + s.c2(F.silu(h))

class Attn(nn.Module):
    def __init__(s, c): super().__init__(); s.n = nn.GroupNorm(8, c); s.q = nn.Conv2d(c, c * 3, 1); s.o = nn.Conv2d(c, c, 1)
    def forward(s, x):
        B, C, H, W = x.shape; q, k, v = s.q(s.n(x)).reshape(B, 3, C, H * W).unbind(1)
        a = torch.softmax(q.transpose(1, 2) @ k / math.sqrt(C), -1); return x + s.o((v @ a.transpose(1, 2)).reshape(B, C, H, W))

class Net(nn.Module):
    def __init__(s, nv, ch=(48, 96, 160)):
        super().__init__(); s.words = nn.Embedding(nv + 1, D)   # last row: "no words"
        s.t1 = nn.Linear(D, D); s.t2 = nn.Linear(D, D); s.inp = nn.Conv2d(3, ch[0], 3, padding=1)
        s.d1 = Res(ch[0], ch[0]); s.p1 = nn.Conv2d(ch[0], ch[0], 3, 2, 1)          # 32 -> 16
        s.d2 = Res(ch[0], ch[1]); s.p2 = nn.Conv2d(ch[1], ch[1], 3, 2, 1)          # 16 -> 8
        s.d3 = Res(ch[1], ch[2]); s.a3 = Attn(ch[2]); s.m = Res(ch[2], ch[2]); s.am = Attn(ch[2])
        s.u3 = Res(ch[2] * 2, ch[1]); s.up2 = nn.Conv2d(ch[1], ch[1], 3, padding=1)  # 8 -> 16
        s.u2 = Res(ch[1] * 2, ch[0]); s.up1 = nn.Conv2d(ch[0], ch[0], 3, padding=1)  # 16 -> 32
        s.u1 = Res(ch[0] * 2, ch[0]); s.out = nn.Sequential(nn.GroupNorm(8, ch[0]), nn.SiLU(), nn.Conv2d(ch[0], 3, 3, padding=1))
    def temb(s, t):
        f = torch.exp(-math.log(10000) * torch.arange(D // 2, dtype=torch.float32) / (D // 2)); a = t[:, None] * 1000 * f[None]
        return torch.cat([a.sin(), a.cos()], 1)
    def forward(s, x, t, c):   # x: noisy picture [-1,1]; t: time in [0,1]; c: word vector (already averaged)
        e = s.t2(F.silu(s.t1(s.temb(t)))) + c
        h0 = s.inp(x); h1 = s.d1(h0, e); h2 = s.d2(s.p1(h1), e); h3 = s.a3(s.d3(s.p2(h2), e)); m = s.am(s.m(h3, e))
        u = s.u3(torch.cat([m, h3], 1), e); u = s.up2(F.interpolate(u, scale_factor=2.0, mode='nearest'))
        u = s.u2(torch.cat([u, h2], 1), e); u = s.up1(F.interpolate(u, scale_factor=2.0, mode='nearest'))
        u = s.u1(torch.cat([u, h1], 1), e); return s.out(u)   # predicts v (velocity), the steadiest target for few-step sampling

def cond(net, tok, nv):   # mean of the word vectors; rows with no words get the "no words" vector
    m = (tok >= 0).float(); E = net.words(tok.clamp(min=0)) * m[..., None]; n = m.sum(1, keepdim=True)
    return torch.where(n > 0, E.sum(1) / n.clamp(min=1), net.words(torch.full((tok.shape[0],), nv, dtype=torch.long)))

def ab(t): return torch.cos((t + .008) / 1.008 * math.pi / 2) ** 2   # cosine noise schedule: how much picture is left at time t

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; smoke = '--smoke' in sys.argv
    data, meta, out = a[0], a[1], a[2]; minutes = float(a[3]) if len(a) > 3 else 300
    os.makedirs(out, exist_ok=True); d = np.load(data); vocab = json.load(open(meta))['vocab']; nv = len(vocab)
    X = torch.tensor(d['x']).permute(0, 3, 1, 2).float() / 127.5 - 1; T = torch.tensor(d['tok']).long()
    # people come in many skin tones and genders: weight each picture by 1 / (pictures sharing its words once those are set aside) so the
    # model sees animals, food and objects as often as people
    drop = {vocab.index(w) for w in ('light', 'medium', 'dark', 'skin', 'tone', 'man', 'woman', 'person') if w in vocab}
    key = [tuple(sorted(int(v) for v in r if v >= 0 and int(v) not in drop)) for r in d['tok']]
    from collections import Counter; cnt = Counter(key); W = torch.tensor([1.0 / cnt[k] for k in key]); W = W / W.sum()
    net = Net(nv); print('params', sum(p.numel() for p in net.parameters()), 'pictures', len(X), 'words', nv, flush=True)
    opt = torch.optim.AdamW(net.parameters(), lr=2e-4, weight_decay=1e-4); ema = {k: v.detach().clone() for k, v in net.state_dict().items()}
    t0 = time.time(); step = 0; B = 64; losses = []
    while True:
        if smoke and step >= 30: break
        if time.time() - t0 > minutes * 60: break
        i = torch.multinomial(W, B, replacement=True); x0 = X[i]; tok = T[i].clone()
        if torch.rand(1) < .5: x0 = x0.flip(3)   # mirror: an emoji facing the other way is still that emoji
        tok[torch.rand(B) < .125] = -1   # learn the no-words case too
        t = torch.rand(B); al = ab(t)[:, None, None, None]; n = torch.randn_like(x0); xt = al.sqrt() * x0 + (1 - al).sqrt() * n
        v = al.sqrt() * n - (1 - al).sqrt() * x0
        loss = F.mse_loss(net(xt, t, cond(net, tok, nv)), v)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); step += 1; losses.append(loss.item())
        with torch.no_grad():
            for k, p in net.state_dict().items():
                if p.dtype.is_floating_point: ema[k].mul_(.999).add_(p, alpha=.001)
        if step % 200 == 0: print(f'step {step} loss {np.mean(losses[-200:]):.4f} {time.time() - t0:.0f}s', flush=True)
        if step % 5000 == 0: torch.save({'ema': ema, 'nv': nv, 'step': step}, os.path.join(out, 'ckpt.pt'))
    torch.save({'ema': ema, 'nv': nv, 'step': step}, os.path.join(out, 'ckpt.pt')); print('done', step, 'steps', f'{time.time() - t0:.0f}s', flush=True)

if __name__ == '__main__': main()
