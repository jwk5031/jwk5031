import sherpa_onnx as s, numpy as np, wave, sys
D='/tmp/claude-0/s/309465620571/scratchpad/st/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
cfg=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(
  duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',
  vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=4))
tts=s.OfflineTts(cfg)
def gen(text, sid=0, speed=1.05, steps=10, seed=7):
    g=s.GenerationConfig(); g.sid=sid; g.speed=speed
    g.extra={'lang':'ko','num_steps':str(steps),'seed':str(seed)}
    a=tts.generate(text,g); return np.array(a.samples,dtype=np.float32), a.sample_rate
def save(path,a,sr):
    with wave.open(path,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    print('speakers', tts.num_speakers, 'sr', tts.sample_rate)
    for sid in range(tts.num_speakers):
        a,sr=gen('1위는 쿠리타 공업. 한 해 매출이 약 4천억 엔입니다.', sid=sid); save(f'st_{sid}.wav',a,sr); print(sid, len(a)/sr)
