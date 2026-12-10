# Measures her face box [cx, cy, h] (fractions of the video) in the first and last frame of every take, with OpenCV's frontal-face Haar cascade
# (haarcascade_frontalface_default.xml from github.com/opencv/opencv, data/haarcascades, saved to /tmp/face/haar.xml). Writes out_<pid>.json; merge into faces.json, then run make_manifest.py.
import cv2, json, sys, os, glob
H='/home/claude/rules-engine-/mind/holo'
cas=cv2.CascadeClassifier('/tmp/face/haar.xml')
def face(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY); h,w=g.shape
    fs=cas.detectMultiScale(g,1.08,5,minSize=(w//14,w//14))
    if len(fs)==0: return None
    x,y,fw,fh=max(fs,key=lambda r:r[2]*r[3]); return [round((x+fw/2)/w,4), round((y+fh/2)/h,4), round(fh/h,4)]
def frames(p):
    cap=cv2.VideoCapture(p); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); out=[]
    for k in (1, max(1,n-3)):
        cap.set(cv2.CAP_PROP_POS_FRAMES,k); ok,f=cap.read()
        if not ok: out.append(None); continue
        f=cv2.resize(f,(360,int(360*f.shape[0]/f.shape[1]))); out.append(face(f))
    return out
files=sys.argv[1:] or sorted(os.path.basename(p) for p in glob.glob(H+'/*.mp4'))
res={}
for i,fn in enumerate(files):
    res[fn]=frames(os.path.join(H,fn))
json.dump(res,open('/tmp/face/out_%s.json'%(os.getpid()),'w'))
print(len(res), sum(1 for v in res.values() if v[0] and v[1]))
