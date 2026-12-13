import subprocess, numpy as np, onnxruntime as ort, wave, sys
D = '/tmp/claude-0/s/309465620571/scratchpad/tts/vits-mimic3-ko_KO-kss_low/'
tok = {}
for line in open(D + 'tokens.txt', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line: continue
    s, i = line.rsplit(' ', 1); tok[s if s else ' '] = int(i)
sess = ort.InferenceSession(D + 'ko_KO-kss_low.onnx')
def ids_for(text):
    ipa = subprocess.run(['espeak-ng', '-q', '-v', 'ko', '--ipa'], input=text, capture_output=True, text=True).stdout
    words = ipa.replace('\n', ' ').split()
    ids = [tok['^'], tok['_']]
    for wi, w in enumerate(words):
        for ch in w:
            if ch in tok: ids += [tok[ch], tok['_']]
        if wi < len(words) - 1: ids += [tok['#'], tok['_']]
    ids += [tok['.'], tok['_'], tok['$']]
    return ids, ipa
def synth(text, length=1.0, noise=0.667, noise_w=0.8):
    ids, ipa = ids_for(text)
    x = np.array([ids], dtype=np.int64)
    out = sess.run(None, {'input': x, 'input_lengths': np.array([len(ids)], dtype=np.int64),
                          'scales': np.array([noise, length, noise_w], dtype=np.float32)})[0]
    return out.squeeze().astype(np.float32), ipa
if __name__ == '__main__':
    a, ipa = synth(sys.argv[1]); print(ipa, len(a) / 22050)
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
        w.writeframes((np.clip(a / max(1e-6, abs(a).max()) * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())
