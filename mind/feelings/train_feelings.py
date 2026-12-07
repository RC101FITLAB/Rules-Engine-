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
W = np.zeros((384, 28), np.float32); b = np.zeros(28, np.float32); pos = Ytr.mean(0); pw = np.clip((1 - pos) / np.maximum(pos, 1e-4), 1, 30) ** .5
sig = lambda z: 1 / (1 + np.exp(-z)); lr = 2.0; mW = np.zeros_like(W); vW = np.zeros_like(W); mb = np.zeros_like(b); vb = np.zeros_like(b)
for ep in range(60):   # full-batch Adam on weighted logistic loss, a little weight decay
    P = sig(Xtr @ W + b); G = (P - Ytr) * (1 + (pw - 1) * Ytr); gW = Xtr.T @ G / len(Xtr) + 1e-4 * W; gb = G.mean(0)
    for (p, g, m, v) in ((W, gW, mW, vW), (b, gb, mb, vb)): m *= .9; m += .1 * g; v *= .999; v += .001 * g * g; p -= .05 * (m / (1 - .9 ** (ep + 1))) / (np.sqrt(v / (1 - .999 ** (ep + 1))) + 1e-8)
    if ep % 10 == 0: print('epoch', ep, 'loss', float(-(Ytr * np.log(P + 1e-7) + (1 - Ytr) * np.log(1 - P + 1e-7)).mean()), flush=True)
Pva, Pte = sig(Xva @ W + b), sig(Xte @ W + b); th = np.zeros(28)
def f1(y, p): tp = (y * p).sum(); return 2 * tp / max(1, y.sum() + p.sum())
for k in range(28): th[k] = max(np.arange(.05, .95, .01), key=lambda t: f1(Yva[:, k], Pva[:, k] > t))
score = {LABELS[k]: round(f1(Yte[:, k], Pte[:, k] > th[k]), 3) for k in range(28)}; macro = round(float(np.mean(list(score.values()))), 3)
print('test F1 per label', score); print('macro F1', macro)
json.dump({'labels': LABELS, 'W': np.round(W.T, 5).tolist(), 'b': np.round(b, 5).tolist(), 'th': np.round(th, 3).tolist(), 'test_f1': score, 'macro_f1': macro,
           'source': 'GoEmotions (Demszky et al. 2020), CC BY 4.0, simplified split; on all-MiniLM-L6-v2 sentence embeddings'}, open(OUT, 'w'))
print('wrote', OUT)
