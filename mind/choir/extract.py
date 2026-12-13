import base64,struct,json,pathlib
d=pathlib.Path('/usr/share/sounds/sf2/TimGM6mb.sf2').read_bytes()
sm=d.index(b'smpl')+8;sh=d.rindex(b'shdr')+8
data=[]
for ix,m in zip(range(493,500),[39,45,51,57,66,75,81]):
 at=sh+46*ix
 start,end,loop,stop,sr=struct.unpack_from('<5I',d,at+20)
 data.append(dict(m=m,sr=sr,loop=loop-start,stop=stop-start,pcm=base64.b64encode(d[sm+2*start:sm+2*end]).decode()))
pathlib.Path(__file__).resolve().parents[1].joinpath('choir-samples.js').write_text('// Seven PCM multisamples from TimGM6mb. See sample credits and GPL-2.\nglobalThis.WickChoirSamples='+json.dumps(data,separators=(',',':'))+';\n')
