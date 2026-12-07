import json, re, unicodedata, numpy as np, onnxruntime as o
D='/home/claude/rules-engine-/mind/'
vocab={w.rstrip('\n'):i for i,w in enumerate(open(D+'meaning/vocab.txt',encoding='utf-8'))}
def basic(t): t=unicodedata.normalize('NFD',t.lower()); t=''.join(c for c in t if unicodedata.category(c)!='Mn'); return re.findall(r"[a-z0-9]+|[^\sa-z0-9]",t)
def wp(w):
    out=[];s=0
    while s<len(w):
        e=len(w);cur=None
        while s<e:
            sub=('##' if s else '')+w[s:e]
            if sub in vocab: cur=sub;break
            e-=1
        if cur is None: return ['[UNK]']
        out.append(cur);s=e
    return out
s=o.InferenceSession(D+'meaning/model_quantized.onnx')
def emb(t):
    i=np.array([[vocab['[CLS]']]+[vocab[p] for w in basic(t) for p in wp(w)][:62]+[vocab['[SEP]']]],np.int64)
    h=s.run(None,{'input_ids':i,'attention_mask':np.ones_like(i),'token_type_ids':np.zeros_like(i)})[0][0].mean(0); return h/np.linalg.norm(h)
F=json.load(open(D+'feelings/feelings.json')); W1=np.array(F['W1']);b1=np.array(F['b1']);W2=np.array(F['W2']);b2=np.array(F['b2']);th=np.array(F['th']);out=F['outputs']
for t in ["My grandma passed away last week.","Nobody at school talks to me.","I just got the job!","My dog is sick and I am scared.","Thank you so much for helping me","Is it bigger than a breadbox?","I'm so angry at my brother right now","I feel kind of lonely tonight."]:
    h=np.maximum(0,W1@emb(t)+b1); p=1/(1+np.exp(-(W2@h+b2)))
    fine=sorted([(out[k],p[k],p[k]>=th[k]) for k in range(28)],key=lambda x:-x[1])[:3]; g=[out[k][6:] for k in range(28,len(out)) if p[k]>=th[k]]
    print(f"{t:36} | "+", ".join(f"{l} {v:.0%}{'*' if on else ''}" for l,v,on in fine)+f" | groups on: {g}")
