import json, subprocess, numpy as np, sys, os
from multiprocessing import Pool
H='/home/claude/rules-engine-/mind/holo/'
M=json.load(open(H+'manifest.json'))['clips']
W,Hh,STEP=12,16,6
def one(c):
    f=c['file']
    try:
        r=subprocess.run(['ffmpeg','-v','error','-i',H+f,'-vf',f"select='not(mod(n\\,{STEP}))',scale={W}:{Hh}:flags=area,format=gray",'-vsync','0','-f','rawvideo','-'],capture_output=True,timeout=120)
        a=np.frombuffer(r.stdout,np.uint8)
        n=len(a)//(W*Hh); return f, a[:n*W*Hh].reshape(n,Hh,W)
    except Exception as e: return f, None
if __name__=='__main__':
    with Pool(2) as p: res=p.map(one, M, chunksize=8)
    np.savez_compressed('/tmp/pose/desc.npz', **{f:a for f,a in res if a is not None})
    print(len(res), sum(a is None for _,a in res))
