# Wick's feelings reader: a small layer on top of his translator (all-MiniLM-L6-v2), learned from GoEmotions
# (Demszky et al. 2020, Google Research, CC BY 4.0): 58k Reddit comments, each labelled by people with 28 emotions.
# Writes mind/feelings/feelings.json: labels, weights [28 x 384], bias, per-label thresholds tuned on the validation split, and scores.
import json, re, unicodedata, sys, numpy as np, onnxruntime as o, pandas as pd, urllib.request, io
D = 'mind/meaning/'; OUT = 'mind/feelings/feelings.json'
vocab = {w.rstrip('\n'): i for i, w in enumerate(open(D + 'vocab.txt', encoding='utf-8'))}
def basic(t): t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn'); return re.findall(r"[a-z0-9]+|[^\sa-z0-9]", t)
def wp(w):
    out = []; s = 0
    while s < len(w):
        e = len(w); cur = None
        while s < e:
            sub = ('##' if s else '') + w[s:e]
            if sub in vocab: cur = sub; break
            e -= 1
        if cur is None: return ['[UNK]']
        out.append(cur); s = e
    return out
def ids(t): return [vocab['[CLS]']] + [vocab[p] for w in basic(t) for p in wp(w)][:62] + [vocab['[SEP]']]
sess = o.InferenceSession(D + 'model_quantized.onnx')
def embed(texts, bs=64):
    out = np.zeros((len(texts), 384), np.float32)
    for i in range(0, len(texts), bs):
        B = [ids(t) for t in texts[i:i + bs]]; L = max(map(len, B)); x = np.zeros((len(B), L), np.int64); m = np.zeros_like(x)
        for j, b in enumerate(B): x[j, :len(b)] = b; m[j, :len(b)] = 1
        h = sess.run(None, {'input_ids': x, 'attention_mask': m, 'token_type_ids': np.zeros_like(x)})[0]
        v = (h * m[..., None]).sum(1) / m.sum(1, keepdims=True); out[i:i + len(B)] = v / np.linalg.norm(v, axis=1, keepdims=True)
        if i % 6400 == 0: print('embedded', i, '/', len(texts), flush=True)
    return out
base = 'https://huggingface.co/datasets/google-research-datasets/go_emotions/resolve/refs%2Fconvert%2Fparquet/simplified/'
def split(n): return pd.read_parquet(io.BytesIO(urllib.request.urlopen(base + n).read()))
tr, va, te = split('train/0000.parquet'), split('validation/0000.parquet'), split('test/0000.parquet')
LABELS = ['admiration','amusement','anger','annoyance','approval','caring','confusion','curiosity','desire','disappointment','disapproval','disgust','embarrassment','excitement','fear','gratitude','grief','joy','love','nervousness','optimism','pride','realization','relief','remorse','sadness','surprise','neutral']
def Y(df): y = np.zeros((len(df), 28), np.float32); [y.__setitem__((i, l), 1) for i, ls in enumerate(df['labels']) for l in ls]; return y
Xtr, Xva, Xte = embed(list(tr.text)), embed(list(va.text)), embed(list(te.text)); Ytr, Yva, Yte = Y(tr), Y(va), Y(te)
GROUPS = {'anger': ['anger', 'annoyance', 'disapproval'], 'disgust': ['disgust'], 'fear': ['fear', 'nervousness'], 'joy': ['joy', 'amusement', 'approval', 'excitement', 'gratitude', 'love', 'optimism', 'relief', 'pride', 'admiration', 'desire', 'caring'],
          'sadness': ['sadness', 'disappointment', 'embarrassment', 'grief', 'remorse'], 'surprise': ['surprise', 'realization', 'confusion', 'curiosity']}   # GoEmotions' own Ekman mapping
GN = list(GROUPS); NL = 28 + len(GN)
def addg(y): g = np.stack([y[:, [LABELS.index(l) for l in GROUPS[k]]].max(1) for k in GN], 1); return np.concatenate([y, g], 1)
Ytr, Yva, Yte = addg(Ytr), addg(Yva), addg(Yte)
rng = np.random.default_rng(7); H = 256; W1 = (rng.standard_normal((384, H)) * np.sqrt(2 / 384)).astype(np.float32); b1 = np.zeros(H, np.float32); W2 = (rng.standard_normal((H, NL)) * np.sqrt(1 / H)).astype(np.float32); b2 = np.zeros(NL, np.float32)
pos = Ytr.mean(0); pw = (np.clip((1 - pos) / np.maximum(pos, 1e-4), 1, 30) ** .5).astype(np.float32)
sig = lambda z: 1 / (1 + np.exp(-z)); P_ = [W1, b1, W2, b2]; M_ = [np.zeros_like(p) for p in P_]; V_ = [np.zeros_like(p) for p in P_]
def fwd(X): h = np.maximum(0, X @ W1 + b1); return h, sig(h @ W2 + b2)
def f1(y, p): tp = (y * p).sum(); return 2 * tp / max(1, y.sum() + p.sum())
best = (-1, None); bs = 1024; step = 0
for ep in range(40):   # mini-batch Adam on weighted logistic loss; keep the epoch with the best validation macro F1 (at 0.5)
    idx = rng.permutation(len(Xtr))
    for k in range(0, len(idx), bs):
        j = idx[k:k + bs]; X, Y = Xtr[j], Ytr[j]; h, P = fwd(X); G = (P - Y) * (1 + (pw - 1) * Y) / len(j)
        gW2 = h.T @ G + 1e-4 * W2; gb2 = G.sum(0); gh = (G @ W2.T) * (h > 0); gW1 = X.T @ gh + 1e-4 * W1; gb1 = gh.sum(0); step += 1
        for p, g, m, v in zip(P_, [gW1, gb1, gW2, gb2], M_, V_): m *= .9; m += .1 * g; v *= .999; v += .001 * g * g; p -= 2e-3 * (m / (1 - .9 ** step)) / (np.sqrt(v / (1 - .999 ** step)) + 1e-8)
    _, Pv = fwd(Xva); mf = np.mean([f1(Yva[:, q], Pv[:, q] > .5) for q in range(NL)])
    if mf > best[0]: best = (mf, [p.copy() for p in P_])
    if ep % 5 == 0: print('epoch', ep, 'val macro F1 @.5', round(float(mf), 3), flush=True)
W1, b1, W2, b2 = best[1]; P_[:] = [W1, b1, W2, b2]
_, Pva = fwd(Xva); _, Pte = fwd(Xte); th = np.zeros(NL)
for k in range(NL): th[k] = max(np.arange(.05, .95, .01), key=lambda t: f1(Yva[:, k], Pva[:, k] > t))
ALL = LABELS + ['group:' + g for g in GN]
score = {ALL[k]: round(float(f1(Yte[:, k], Pte[:, k] > th[k])), 3) for k in range(NL)}; macro = round(float(np.mean([score[l] for l in LABELS])), 3); gmacro = round(float(np.mean([score['group:' + g] for g in GN])), 3)
print('test F1', score); print('macro F1 (28)', macro, 'groups', gmacro)
json.dump({'labels': LABELS, 'groups': GROUPS, 'outputs': ALL, 'W1': np.round(W1.T, 5).tolist(), 'b1': np.round(b1, 5).tolist(), 'W2': np.round(W2.T, 5).tolist(), 'b2': np.round(b2, 5).tolist(), 'th': np.round(th, 3).tolist(), 'test_f1': score, 'macro_f1': macro, 'group_macro_f1': gmacro,
           'source': 'GoEmotions (Demszky et al. 2020), CC BY 4.0, simplified split; a 384-256-34 layer on all-MiniLM-L6-v2 sentence embeddings'}, open(OUT, 'w'))
print('wrote', OUT)
