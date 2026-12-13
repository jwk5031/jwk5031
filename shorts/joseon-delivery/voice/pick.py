import sys, json, difflib, wave, numpy as np
sys.path.insert(0, '.')
from ko_tts import synth
import sherpa_onnx
D='sherpa-onnx-zipformer-korean-2024-06-24/'
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-99-avg-1.int8.onnx',decoder=D+'decoder-epoch-99-avg-1.int8.onnx',joiner=D+'joiner-epoch-99-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=4)
def asr(a):
    s=r.create_stream(); s.accept_waveform(22050,a); r.decode_stream(s); return s.result.text
norm=lambda s:''.join(c for c in s if c.isalnum())
LINES=json.load(open('lines.json'))
res={}
for key,(target,cands) in LINES.items():
    best=None
    for c in cands:
        for k in range(4):
            a,_=synth(c, length=1.05)
            a=a/abs(a).max()*0.9
            txt=asr(a); sc=difflib.SequenceMatcher(None,norm(target),norm(txt)).ratio()
            if not best or sc>best[0]: best=(sc,c,txt,a)
    sc,c,txt,a=best; res[key]=(sc,c,txt,len(a)/22050)
    with wave.open(f'lines/{key}.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes((a*32767).astype(np.int16).tobytes())
    print(f'{key} {sc:.2f} {len(a)/22050:.2f}s | {c} => {txt}', flush=True)
