import sys, json, difflib, numpy as np, wave, os
sys.path.insert(0,'.')
from st_tts import gen, save
import sherpa_onnx
D='tts/sherpa-onnx-zipformer-korean-2024-06-24/'
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-99-avg-1.int8.onnx',decoder=D+'decoder-epoch-99-avg-1.int8.onnx',joiner=D+'joiner-epoch-99-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=4)
def asr(a,sr):
    s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); return s.result.text
DIG={'0':'영','1':'일','2':'이','3':'삼','4':'사','5':'오','6':'육','7':'칠','8':'팔','9':'구'}
norm=lambda s:''.join(DIG.get(c,c) for c in s if c.isalnum())
L=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True); SID=int(sys.argv[3])
for k,(text,win) in L.items():
    best=None
    for seed in range(1,int(os.environ.get("NSEED","7"))):
        a,sr=gen(text,sid=SID,speed=1.05,steps=12,seed=seed)
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+2000]
        sc=difflib.SequenceMatcher(None,norm(text),norm(asr(a,sr))).ratio()
        dur=len(a)/sr; pen=max(0,dur-win)*0.1
        if not best or sc-pen>best[0]: best=(sc-pen,sc,dur,a,sr,asr(a,sr))
    _,sc,dur,a,sr,txt=best
    save(f'{out}/{k}.wav',a/np.abs(a).max()*0.9,sr); print(k,f'{sc:.2f}',f'{dur:.2f}s/{win}',txt,flush=True)
