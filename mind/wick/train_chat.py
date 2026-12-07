# Wick grows up: fine-tune SmolLM2-360M-Instruct (Hugging Face, Apache-2.0) on human-written conversations, with the exact system prompt
# Wick runs with in Rules Engine (system.txt), so he learns to be that Wick: short, warm, curious, honest about being small.
# Data (human-written only, Jason's choice 2026-12-06; empathy is Wick's core, so most of it is listening and support):
#   ESConv (Liu et al. 2021, CC BY-NC 4.0): help-seekers and trained supporters; the supporter's lines become Wick's.
#   OpenAssistant oasst2 (Apache-2.0): volunteer-written conversations; best-ranked English replies, kept only when short and plain.
#   EmpatheticDialogues (Rashkin et al. 2019, CC BY-NC 4.0): crowdworkers talking about real feelings; the listener's lines become Wick's.
# Runs on GitHub's free CPU runner with LoRA adapters (rank 16 on every projection), loss on Wick's lines only, time-boxed.
# Prints the same test conversations before and after so the change can be judged, and the held-out loss before and after.
# Usage: python train_chat.py OUTDIR [minutes]
import os, sys, re, csv, json, math, time, random, tarfile, urllib.request
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model

torch.set_num_threads(os.cpu_count() or 4); random.seed(7); torch.manual_seed(7)
OUT = sys.argv[1]; MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 280; os.makedirs(OUT, exist_ok=True)
RESUME = os.environ.get('WICK_RESUME') or None; RESUME_RUN = os.environ.get('WICK_RESUME_RUN') or None; SKIP = int(os.environ.get('WICK_SKIP') or 0); STEP0 = int(os.environ.get('WICK_STEP0') or 0)   # continue an earlier run
BASE = 'HuggingFaceTB/SmolLM2-360M-Instruct'; SYSTEM = open(os.path.join(os.path.dirname(__file__), 'system.txt')).read().strip(); MAXLEN = 384

UNKIND = re.compile(r'\b(stupid|idiot|dumb|moron|shut up|antisocial|pathetic|lazy|ugly|hate (you|people|humans)|loser|whatever)\b', re.I)
def plain(t):
    return not UNKIND.search(t) and not re.search(r'```|https?://|\bAs an AI\b|\blanguage model\b|\bOpenAssistant\b|\bOpen Assistant\b|\bLAION\b|^\s*[-*\d]+[.)]\s', t, re.I | re.M)

def short(t, limit=70):   # the first sentences of a long reply, up to about 70 words, ending on a sentence
    out = []
    for s in re.split(r'(?<=[.!?])\s+', t.strip().split('\n\n')[0]):
        if len(' '.join(out + [s]).split()) > limit: break
        out.append(s)
    return ' '.join(out) if out else t

def oasst():
    from datasets import load_dataset
    rows = [r for s in ('train', 'validation') for r in load_dataset('OpenAssistant/oasst2', split=s) if r['lang'] == 'en' and not r['deleted']]
    kids = {}; byid = {r['message_id']: r for r in rows}
    for r in rows:
        if r['parent_id']: kids.setdefault(r['parent_id'], []).append(r)
    convs = []
    def walk(msg, path):
        path = path + [msg]; ch = kids.get(msg['message_id'], [])
        if msg['role'] == 'prompter':
            reps = sorted([c for c in ch if c['rank'] is not None], key=lambda c: c['rank'])[:1] or ch[:1]
            if not reps: return
            rep = reps[0]
            ls = [l for l in rep['text'].strip().split('\n') if l.strip()]; verse = len(ls) >= 4 and sum(len(l.split()) <= 12 for l in ls) >= .8 * len(ls)   # poems and songs keep their lines
            if plain(rep['text']) and not verse and len(rep['text'].split()) > 80: rep = dict(rep, text=short(rep['text']))   # long but plain: keep its opening sentences
            words = len(rep['text'].split())
            if words > (130 if verse else 80) or words < 2 or not plain(rep['text']) or len(msg['text'].split()) > 160:
                if len(path) > 1: convs.append(path[:-1])   # stop before a long or listy reply
                return
            walk(rep, path)
        else:
            nxt = [c for c in ch if c['role'] == 'prompter']
            if not nxt or len(path) >= 8: convs.append(path); return
            walk(random.choice(nxt), path)
    for r in rows:
        if r['parent_id'] is None: walk(r, [])
    out = [[('user' if m['role'] == 'prompter' else 'assistant', m['text'].strip()) for m in c] for c in convs if len(c) >= 2 and c[-1]['role'] == 'assistant']
    print('oasst2 conversations kept:', len(out), flush=True); return out

def empathetic():
    url = 'https://dl.fbaipublicfiles.com/parl/empatheticdialogues/empatheticdialogues.tar.gz'; tgz = '/tmp/ed.tgz'; raw = None
    try:
        if not os.path.exists(tgz):
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) wick-train'}); open(tgz, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
        with tarfile.open(tgz) as tf: raw = tf.extractfile('empatheticdialogues/train.csv').read().decode('utf8')
    except Exception as e: print('EmpatheticDialogues original download failed:', e, '- trying the Hugging Face copy', flush=True)
    if raw is None:   # Hugging Face's parquet copy of the same data
        from huggingface_hub import HfApi, hf_hub_download; import pandas as pd
        fs = [f for f in HfApi().list_repo_files('facebook/empathetic_dialogues', repo_type='dataset', revision='refs/convert/parquet') if f.endswith('.parquet') and 'train' in f]
        df = pd.concat([pd.read_parquet(hf_hub_download('facebook/empathetic_dialogues', f, repo_type='dataset', revision='refs/convert/parquet')) for f in fs])
        conv = {}
        for r in df.itertuples(): conv.setdefault(r.conv_id, []).append((int(r.utterance_idx), str(r.utterance).replace('_comma_', ',').strip()))
        return finish(conv)
    conv = {}
    for line in raw.split('\n')[1:]:
        p = line.split(',')
        if len(p) < 6: continue
        conv.setdefault(p[0], []).append((int(p[1]), p[5].replace('_comma_', ',').strip()))
    return finish(conv)

def esconv():   # ESConv (Liu et al. 2021, CC BY-NC 4.0): help-seekers and trained supporters; the supporter's lines become Wick's
    url = 'https://raw.githubusercontent.com/thu-coai/Emotional-Support-Conversation/main/ESConv.json'; out = []
    try: data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'wick-train'}), timeout=120).read())
    except Exception as e: print('ESConv download failed:', e, flush=True); return []
    for d in data:
        turns = []
        for u in d['dialog']:
            role = 'assistant' if u['speaker'] == 'supporter' else 'user'; text = u['content'].strip()
            if turns and turns[-1][0] == role: turns[-1] = (role, turns[-1][1] + ' ' + text)
            else: turns.append((role, text))
        if turns and turns[0][0] == 'assistant': turns = turns[1:]
        for i in range(0, len(turns), 6):   # windows of a few exchanges, each ending on the supporter
            w = turns[max(0, i - 2):i + 6]
            if w and w[0][0] == 'assistant': w = w[1:]
            while w and w[-1][0] != 'assistant': w = w[:-1]
            if len(w) >= 2 and all(plain(t) for r, t in w if r == 'assistant'): out.append(w)
    print('ESConv conversation windows:', len(out), flush=True); return out

def finish(conv):
    out = []
    for k, us in conv.items():
        us = [u for _, u in sorted(us)]
        if len(us) < 2: continue
        out.append([('user' if i % 2 == 0 else 'assistant', u) for i, u in enumerate(us) if u])
    out = [c for c in out if c[-1][0] == 'assistant' or len(c) > 2]
    out = [c if c[-1][0] == 'assistant' else c[:-1] for c in out]
    print('EmpatheticDialogues conversations:', len(out), flush=True); return out

def encode(tok, conv):   # SmolLM2 chat format; labels only on Wick's lines
    ids, lab = [], []
    def add(text, train):
        t = tok(text, add_special_tokens=False)['input_ids']; ids.extend(t); lab.extend(t if train else [-100] * len(t))
    add(f'<|im_start|>system\n{SYSTEM}<|im_end|>\n', False)
    for role, text in conv:
        add(f'<|im_start|>{role}\n', False); add(f'{text}<|im_end|>\n', role == 'assistant')
    return ids[:MAXLEN], lab[:MAXLEN]

TESTS = [['My grandma passed away last week.'], ['Nobody at school talks to me.'], ['Hi Wick, who are you?'], ['I had a really rough day at work today.'], ['Can you help me plan a small birthday party for my daughter?'],
         ['What is the capital of France?'], ['Write me a tiny poem about the rain.'], ['I feel kind of lonely tonight.'],
         ['What do you think about people?'], ['My dog is sick and I am scared.'], ['Do you have feelings?'],
         ['I just got the job!', 'Thanks! I start Monday. Any advice for the first day?'],
         ['What color light would you draw for a stranger?', 'Red. Give it a five-word name.', 'What does it do on a rainy walk?']]   # Astra's voice check (2026-12-06): one detail, follows the visitor's choice, finishes the sentence

def chat(model, tok, turns):
    msgs = [{'role': 'system', 'content': SYSTEM}]; out = []
    for u in turns:
        msgs.append({'role': 'user', 'content': u}); p = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors='pt')
        if not torch.is_tensor(p): p = p['input_ids']   # newer transformers return a dict
        with torch.no_grad(): g = model.generate(p, max_new_tokens=90, do_sample=True, temperature=.7, top_p=.9, repetition_penalty=1.1, pad_token_id=tok.eos_token_id)
        r = tok.decode(g[0, p.shape[1]:], skip_special_tokens=True).strip(); msgs.append({'role': 'assistant', 'content': r}); out.append((u, r))
    return out

def heldout(model, data):
    model.eval(); tot = n = 0
    with torch.no_grad():
        for ids, lab in data:
            x = torch.tensor([ids]); y = torch.tensor([lab]); l = model(input_ids=x, labels=y).loss; k = sum(1 for v in lab[1:] if v != -100); tot += l.item() * k; n += k
    return tot / max(1, n)

def show(title, model, tok):
    print(f'\n===== {title} =====', flush=True); torch.manual_seed(1)
    for turns in TESTS:
        for u, r in chat(model, tok, turns): print(f'YOU: {u}\nWICK: {r}', flush=True)
        print('--', flush=True)

def main():
    t0 = time.time(); src = RESUME or BASE; tok = AutoTokenizer.from_pretrained(BASE); model = AutoModelForCausalLM.from_pretrained(src, torch_dtype=torch.float32)
    if RESUME: print('resuming from', RESUME, '(an earlier run merged Wick), skipping its first', SKIP, 'batches', flush=True)
    ed = empathetic(); random.shuffle(ed); es = esconv(); convs = oasst() + ed[:12000] + es; import gc; gc.collect()   # empathy is Wick's core (Jason, 2026-12-06): most of what he learns is listening and support. Conversations are not shuffled here (the batches are, below); kept as run 47707869357 had it so a resumed run sees the same batch order
    data = [encode(tok, c) for c in convs]; data = [d for d in data if any(v != -100 for v in d[1])]
    held, train = data[:200], data[200:]; print('train examples', len(train), 'tokens', sum(len(d[0]) for d in train), flush=True)
    show('BEFORE (' + ('Wick so far' if RESUME else 'SmolLM2-360M-Instruct') + ', Wick system prompt)', model, tok); before = heldout(model, held); print('held-out loss before', round(before, 4), flush=True)
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=.05, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'], task_type='CAUSAL_LM'))
    model.print_trainable_parameters(); model.enable_input_require_grads(); model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False}); model.config.use_cache = False   # recompute instead of storing every layer's activations: fits the runner's 16 GB
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4, weight_decay=0.0)
    train.sort(key=lambda d: len(d[0])); batches = [train[i:i + 4] for i in range(0, len(train), 4)]; random.shuffle(batches); ACC = 2; micro = 0   # 4 conversations a pass, 2 passes a step
    budget = MINUTES * 60 - (time.time() - t0) - 25 * 60   # leave time for the after-tests, merge and save
    total = len(batches) * 2 // 2; warm = 20 if RESUME else 50; step = 0; seen = 0; tstart = time.time(); model.train()
    for ep in range(2):
        for bi, b in enumerate(batches):
            if ep == 0 and bi < SKIP: continue   # a resumed run: these were learned last time
            if time.time() - tstart > budget: break
            L = max(len(d[0]) for d in b); x = torch.full((len(b), L), tok.pad_token_id or 0); y = torch.full((len(b), L), -100); m = torch.zeros((len(b), L), dtype=torch.long)
            for i, (ids, lab) in enumerate(b): x[i, :len(ids)] = torch.tensor(ids); y[i, :len(lab)] = torch.tensor(lab); m[i, :len(ids)] = 1
            lr = 2e-4 * min(1, (step + 1) / warm) * (.5 + .5 * math.cos(math.pi * min(1, (step + STEP0) / total)))
            for gp in opt.param_groups: gp['lr'] = lr
            loss = model(input_ids=x, attention_mask=m, labels=y).loss; (loss / ACC).backward(); seen += int(m.sum()); micro += 1
            if micro % ACC: continue
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(); step += 1
            if step % 25 == 0: el = time.time() - tstart; print(f'step {step}/{total} loss {loss.item():.3f} tokens {seen} ({seen / el:.0f}/s) {el / 60:.0f} min', flush=True)
        else: continue
        break
    print('trained', step, 'batches,', seen, 'tokens', flush=True)
    model.gradient_checkpointing_disable(); model.config.use_cache = True; model = model.merge_and_unload(); model.eval(); after = heldout(model, held); print('held-out loss after', round(after, 4), 'before', round(before, 4), flush=True)
    show('AFTER (Wick, fine-tuned)', model, tok)
    model = model.to(torch.bfloat16); model.save_pretrained(OUT, safe_serialization=True); tok.save_pretrained(OUT)
    json.dump({'base': BASE, 'resumed_from': RESUME_RUN, 'steps_before': STEP0, 'steps': step, 'tokens': seen, 'heldout_before': before, 'heldout_after': after, 'system': SYSTEM}, open(os.path.join(OUT, 'wick-train.json'), 'w'), indent=1)
    print('saved', OUT, f'{(time.time() - t0) / 60:.0f} min', flush=True)

if __name__ == '__main__': main()
