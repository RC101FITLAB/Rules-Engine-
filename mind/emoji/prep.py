# Wick's emoji: the training set.
# Pictures: Noto Emoji 2D PNGs (Apache License 2.0, Google) and Twemoji 72x72 PNGs (CC BY 4.0, Twitter, Inc. and other contributors),
# each scaled to 32x32 and laid on the field's dark background. Words: each emoji's English name and aliases (the `emoji` package),
# split into plain words. Every picture is paired with its words; that pairing is all the model learns from.
# Usage: python prep.py NOTO_PNG_DIR TWEMOJI_PNG_DIR OUT.npz
import os, re, sys, json, numpy as np
from PIL import Image
import emoji

BG = (10, 16, 20)   # the field's background
STOP = {'with', 'of', 'and', 'the', 'a', 'in', 'on', 'for', 'to', 'button', 'symbol', 'sign', 'mark'}

def words_for(ch):
    d = emoji.EMOJI_DATA.get(ch) or emoji.EMOJI_DATA.get(ch + '️') or emoji.EMOJI_DATA.get(ch.replace('️', ''))
    if not d: return None
    names = [d['en']] + d.get('alias', [])
    ws = []
    for n in names:
        for w in re.split(r'[_\-:\s]+', n.lower()):
            w = re.sub(r'[^a-z0-9]', '', w)
            if w and w not in STOP and not w.isdigit() and w not in ws: ws.append(w)
    return ws

def load(path):
    im = Image.open(path).convert('RGBA'); w, h = im.size; s = max(w, h)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(im, ((s - w) // 2, (s - h) // 2))
    sq = sq.resize((32, 32), Image.LANCZOS)
    bg = Image.new('RGBA', (32, 32), BG + (255,)); bg.alpha_composite(sq)
    return np.asarray(bg.convert('RGB'), dtype=np.uint8)

def chars_from(name, prefix):
    stem = os.path.splitext(name)[0]
    if prefix and stem.startswith(prefix): stem = stem[len(prefix):]
    try: return ''.join(chr(int(c, 16)) for c in re.split(r'[_\-]', stem))
    except ValueError: return None

def main(noto, tw, out):
    imgs, caps, src = [], [], []
    for d, prefix, tag in ((noto, 'emoji_u', 'noto'), (tw, '', 'twemoji')):
        for f in sorted(os.listdir(d)):
            if not f.endswith('.png'): continue
            ch = chars_from(f, prefix)
            if not ch: continue
            ws = words_for(ch)
            if not ws: continue
            imgs.append(load(os.path.join(d, f))); caps.append(ws); src.append(tag)
    vocab = sorted({w for ws in caps for w in ws})
    idx = {w: i for i, w in enumerate(vocab)}
    L = 12; tok = np.full((len(caps), L), -1, np.int32)
    for i, ws in enumerate(caps):
        for j, w in enumerate(ws[:L]): tok[i, j] = idx[w]
    np.savez_compressed(out, x=np.stack(imgs), tok=tok)
    json.dump({'vocab': vocab, 'count': len(imgs), 'sources': {'noto': src.count('noto'), 'twemoji': src.count('twemoji')}}, open(os.path.splitext(out)[0] + '.json', 'w'))
    print(len(imgs), 'pictures,', len(vocab), 'words', {'noto': src.count('noto'), 'twemoji': src.count('twemoji')})

if __name__ == '__main__': main(*sys.argv[1:4])
