# Wick's eyes: torchvision MobileNetV3-Large (ImageNet-1k, BSD-3-Clause weights) exported to ONNX with two outputs: the 1000 class
# scores and one early feature layer (what it "sees" at 28x28), so Rules Engine can draw real activations. Also maps every ImageNet
# label to the closest thing the 20 questions engine knows, with the translator (all-MiniLM-L6-v2), so the engine can join in.
import torch, torchvision, json, numpy as np, onnxruntime as o, re, unicodedata
w = torchvision.models.MobileNet_V3_Large_Weights.IMAGENET1K_V2; m = torchvision.models.mobilenet_v3_large(weights=w).eval()
class Two(torch.nn.Module):
    def __init__(s, m): super().__init__(); s.m = m
    def forward(s, x):
        f = x; early = None
        for i, l in enumerate(s.m.features):
            f = l(f)
            if i == 4: early = f.abs().mean(1, keepdim=True)   # 1 x 1 x 28 x 28: how strongly anything fired at each spot
        f = s.m.avgpool(f).flatten(1); return s.m.classifier(f), early
torch.onnx.export(Two(m), torch.randn(1, 3, 224, 224), 'mind/eyes/eyes.onnx', input_names=['image'], output_names=['logits', 'early'], opset_version=17, dynamo=False)
cats = w.meta['categories']; json.dump(cats, open('mind/eyes/labels.json', 'w'))
D = 'mind/meaning/'; vocab = {x.rstrip('\n'): i for i, x in enumerate(open(D + 'vocab.txt', encoding='utf-8'))}
def basic(t): t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn'); return re.findall(r"[a-z0-9]+|[^\sa-z0-9]", t)
def wp(x):
    out = []; s = 0
    while s < len(x):
        e = len(x); cur = None
        while s < e:
            sub = ('##' if s else '') + x[s:e]
            if sub in vocab: cur = sub; break
            e -= 1
        if cur is None: return ['[UNK]']
        out.append(cur); s = e
    return out
sess = o.InferenceSession(D + 'model_quantized.onnx')
def emb(t):
    i = np.array([[vocab['[CLS]']] + [vocab[p] for x in basic(t) for p in wp(x)][:62] + [vocab['[SEP]']]], np.int64)
    h = sess.run(None, {'input_ids': i, 'attention_mask': np.ones_like(i), 'token_type_ids': np.zeros_like(i)})[0][0].mean(0); return h / np.linalg.norm(h)
names = json.load(open('mind/eyes/kb_names.json')); NE = np.stack([emb(n) for n in names]); out = []
for c in cats: s = NE @ emb(c); k = int(s.argmax()); out.append([names[k], round(float(s[k]), 3)])
json.dump(out, open('mind/eyes/label_to_kb.json', 'w')); print('exported; e.g.', list(zip(cats[:3], out[:3])), list(zip(cats[504:507], out[504:507])))
