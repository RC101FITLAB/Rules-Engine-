# Reference: what the official implementation says for one chat prompt (greedy). The JS engine must agree.
import json, sys, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
d = sys.argv[1]
tok = AutoTokenizer.from_pretrained(d); model = AutoModelForCausalLM.from_pretrained(d, torch_dtype=torch.float32); model.eval()
msgs = [{"role": "user", "content": "Hi! What is your favourite colour?"}]
prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
ids = tok(prompt, return_tensors="pt").input_ids
with torch.no_grad():
    first = model(ids).logits[0, -1]
    top = torch.topk(first, 5)
    out = model.generate(ids, max_new_tokens=24, do_sample=False)
gen = out[0, ids.shape[1]:].tolist()
json.dump({"prompt": prompt, "ids": ids[0].tolist(), "top5": top.indices.tolist(), "top5_logits": [round(v, 3) for v in top.values.tolist()], "gen": gen, "text": tok.decode(gen)}, open("ref.json", "w"))
print(json.dumps({"prompt": prompt, "n_ids": ids.shape[1], "top5": top.indices.tolist(), "text": tok.decode(gen)}))
