"""Generates background music + sound effects for the short (no external assets)."""
import numpy as np, wave

SR = 44100
DUR = 55.0
N = int(SR * DUR)
mix = np.zeros(N)
rng = np.random.default_rng(3)

def add(sig, t, gain=1.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i]
    mix[i:i + len(sig)] += sig * gain

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def pluck(freq, dur=1.2, decay=0.996):
    # Karplus-Strong: gayageum-like plucked string
    n = int(SR * dur); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = decay * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out

def tone(freq, dur, kind='sine'):
    t = np.arange(int(SR * dur)) / SR
    if callable(freq): ph = 2 * np.pi * np.cumsum(freq(t)) / SR
    else: ph = 2 * np.pi * freq * t
    return np.sin(ph) if kind == 'sine' else np.sign(np.sin(ph)) * 0.5

def noise(dur): return rng.uniform(-1, 1, int(SR * dur))

def lowpass(x, k=0.1):
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y

# ---- BGM: pentatonic (C D E G A) at 112 bpm ----
bpm = 120; beat = 60 / bpm
notes = {'C4': 261.6, 'D4': 293.7, 'E4': 329.6, 'G4': 392.0, 'A4': 440.0, 'C5': 523.3, 'D5': 587.3, 'E5': 659.3, 'G3': 196.0, 'A3': 220.0, 'C3': 130.8}
cache = {}
def P(n):
    if n not in cache: cache[n] = pluck(notes[n], 1.0)
    return cache[n]
melody = ['A4', None, 'C5', 'A4', 'G4', None, 'E4', 'G4', 'A4', None, 'C5', 'D5', 'E5', 'D5', 'C5', None,
          'A4', None, 'C5', 'A4', 'G4', None, 'E4', 'D4', 'E4', None, 'G4', 'E4', 'D4', 'C4', 'D4', None]
bass = ['A3', 'A3', 'G3', 'C3']
def janggu_deong():
    t = np.arange(int(SR * 0.35)) / SR
    return np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
def janggu_kung():
    return lowpass(noise(0.12), 0.35) * env(int(SR * 0.12), 0.001, 0.03) * 2.5
def janggu_deok():
    return noise(0.05) * env(int(SR * 0.05), 0.0005, 0.01)

music = np.zeros(N)
def madd(sig, t, g):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i]; music[i:i + len(s)] += s * g
t = 0.0; k = 0
while t < DUR:
    m = melody[k % len(melody)]
    if m: madd(P(m), t, 0.35)
    if k % 2 == 0 and k % 8 == 0: madd(P(bass[(k // 8) % 4]), t, 0.45)
    if k % 4 == 0: madd(janggu_deong(), t, 0.7)
    elif k % 4 == 2: madd(janggu_kung(), t, 0.5)
    if k % 2 == 1: madd(janggu_deok(), t, 0.25)
    t += beat / 2; k += 1
# duck music during 18.2-22 (tension) and 24.2-26 (freeze)
g = np.ones(N); tt = np.arange(N) / SR
g[(tt > 36.3) & (tt < 37.5)] = 0.5
g *= np.clip((DUR - tt) / 1.2, 0, 1)  # fade out
music *= g
mix += music * 0.6

# ---- SFX ----
def pop():
    return tone(lambda t: 500 + 900 * np.exp(-t * 40), 0.12) * env(int(SR * 0.12), 0.001, 0.04)
def whoosh():
    n = noise(0.35); e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    return lowpass(n, 0.15) * e * 2
def ding():
    n = int(SR * 1.2)
    return (tone(1318.5, 1.2) + 0.5 * tone(2637, 1.2)) * env(n, 0.002, 0.35)
def tap():
    return tone(1800, 0.04) * env(int(SR * 0.04), 0.0005, 0.01)
def growl():
    t = np.arange(int(SR * 0.8)) / SR
    return lowpass(noise(0.8), 0.04) * 6 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / 0.8)
def hoof():
    return lowpass(noise(0.06), 0.25) * env(int(SR * 0.06), 0.0005, 0.015) * 3
def boom():
    t = np.arange(int(SR * 0.9)) / SR
    return np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 8)) * t) * np.exp(-t * 3)
def sparkle():
    out = np.zeros(int(SR * 0.9))
    for i, f in enumerate([2093, 2637, 3136, 4186]):
        s = tone(f, 0.4) * env(int(SR * 0.4), 0.001, 0.12); j = int(i * 0.09 * SR)
        out[j:j + len(s)] += s
    return out
def sad():
    out = np.zeros(int(SR * 2.4))
    for i, f in enumerate([392, 370, 349]):
        s = tone(f, 0.45, 'sq') * env(int(SR * 0.45), 0.01, 0.5); j = int(i * 0.45 * SR); out[j:j + len(s)] += s
    t = np.arange(int(SR * 0.9)) / SR
    s = np.sign(np.sin(2 * np.pi * np.cumsum(330 - 40 * t + 6 * np.sin(2 * np.pi * 6 * t)) / SR)) * 0.5 * np.exp(-t * 1.5)
    j = int(1.35 * SR); out[j:j + len(s)] += s
    return lowpass(out, 0.2)
def thump():
    return boom()[: int(SR * 0.4)] * 1.2

for tt_ in [0.05, 0.5, 1.0, 1.5, 1.9]: add(pop(), tt_, 0.5)
for tt_ in [4.0, 10.0, 17.0, 22.0, 29.0, 35.0, 41.0, 49.0]: add(whoosh(), tt_ - 0.15, 0.5)
for i in range(10): add(tap(), 4.5 + i * 0.5, 0.25)
add(sparkle(), 6.0, 0.4); add(pop(), 6.6, 0.4)
for tt_ in [10.6, 11.1, 11.6]: add(pop(), tt_, 0.4)
add(boom(), 12.9, 0.7); add(ding(), 12.95, 0.3)
add(pop(), 18.2, 0.45)
for tt_ in [22.1, 22.3, 23.2, 23.7, 24.2]: add(pop(), tt_, 0.4)
add(ding(), 25.2, 0.3)
add(pop(), 29.1, 0.4); add(pop(), 29.5, 0.4)
add(boom(), 31.0, 0.7)
add(pop(), 31.6, 0.35); add(sad(), 32.4, 0.25)
add(pop(), 35.1, 0.4)
add(boom(), 36.4, 0.8)
for tt_ in [38.0, 38.3, 38.6]: add(pop(), tt_, 0.4)
for tt_ in [41.1, 41.4, 43.6, 45.0, 46.2]: add(pop(), tt_, 0.45)
add(sparkle(), 41.4, 0.4); add(ding(), 46.3, 0.3)
for tt_ in [49.1, 49.5, 49.9, 50.9, 52.0]: add(pop(), tt_, 0.45)
# ---- narration (voice/NN.wav, 44.1kHz mono) with music ducking ----
import os
VOICE = [('01', 0.35), ('02', 4.4), ('03', 10.4), ('04', 17.35), ('05', 22.4), ('06', 29.3), ('07', 35.3), ('08', 41.3), ('09', 42.9), ('10', 49.4)]
voice = np.zeros(N)
for key, start in VOICE:
    f = os.path.join('voice', key + '.wav')
    if not os.path.exists(f): continue
    with wave.open(f) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    i = int(start * SR); v = v[: N - i]
    voice[i:i + len(v)] += v / max(1e-6, np.abs(v).max()) * 0.95
if voice.any():
    act = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(SR * 0.15)) / (SR * 0.15), 'same')
    duck = 1 - 0.55 * np.clip(act * 3, 0, 1)
    mix = mix * duck + voice * 1.1
mix = np.tanh(mix * 0.9) * 0.85
st = np.stack([mix, mix], 1)
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', np.abs(mix).max())
