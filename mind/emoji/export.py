# Wick's emoji: export the trained model for the browser and draw a sheet of samples to check it.
# Writes OUT/wick-emoji.onnx (inputs x [B,3,32,32], t [B], c [B,128]; output v), OUT/words.bin (float32 word vectors, last row = no words),
# OUT/vocab.json, OUT/samples.png (each row a prompt). Sampling: DDIM on the v target, classifier-free guidance.
import sys, os, json, math, numpy as np, torch
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from train import Net, ab, D

def sample(net, words, vocab, n=8, steps=25, g=3.0, seed=0):
    torch.manual_seed(seed); idx = [vocab.index(w) for w in words if w in vocab]; E = net.words.weight.detach()
    c = E[idx].mean(0) if idx else E[-1]; cu = E[-1]; x = torch.randn(n, 3, 32, 32)
    ts = torch.linspace(1, 0, steps + 1)
    with torch.no_grad():
        for k in range(steps):
            t, tn = ts[k], ts[k + 1]; a, an = ab(t), ab(tn); tt = torch.full((n,), float(t))
            v = net(torch.cat([x, x]), torch.cat([tt, tt]), torch.cat([c.expand(n, D), cu.expand(n, D)])); vc, vu = v.chunk(2); v = vu + g * (vc - vu)
            x0 = (a.sqrt() * x - (1 - a).sqrt() * v).clamp(-1, 1); eps = (1 - a).sqrt() * x + a.sqrt() * v
            x = an.sqrt() * x0 + (1 - an).sqrt() * eps
    return ((x0.clamp(-1, 1) + 1) * 127.5).byte().permute(0, 2, 3, 1).numpy()

def main(ckpt, meta, out):
    os.makedirs(out, exist_ok=True); vocab = json.load(open(meta))['vocab']; s = torch.load(ckpt, map_location='cpu'); net = Net(s['nv']); net.load_state_dict(s['ema']); net.eval()
    torch.onnx.export(net, (torch.randn(2, 3, 32, 32), torch.rand(2), torch.randn(2, D)), os.path.join(out, 'wick-emoji.onnx'), input_names=['x', 't', 'c'], output_names=['v'],
                      dynamic_axes={'x': {0: 'b'}, 't': {0: 'b'}, 'c': {0: 'b'}, 'v': {0: 'b'}}, opset_version=17, dynamo=False)
    net.words.weight.detach().numpy().astype(np.float32).tofile(os.path.join(out, 'words.bin'))
    json.dump({'vocab': vocab, 'dim': D, 'steps_trained': s['step']}, open(os.path.join(out, 'vocab.json'), 'w'))
    prompts = [['cat'], ['dog'], ['smiling', 'face'], ['heart'], ['pizza'], ['tree'], ['rocket'], ['robot'], ['crying', 'face'], ['fire'], ['star'], ['cat', 'heart']]
    sheet = Image.new('RGB', (8 * 34, len(prompts) * 34), (0, 0, 0))
    for r, p in enumerate(prompts):
        for k, im in enumerate(sample(net, p, vocab, 8, seed=r)): sheet.paste(Image.fromarray(im), (k * 34 + 1, r * 34 + 1))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(out, 'samples.png'))
    print('exported', s['step'], 'steps', os.path.getsize(os.path.join(out, 'wick-emoji.onnx')) // 1024, 'KB')

if __name__ == '__main__': main(*sys.argv[1:4])
