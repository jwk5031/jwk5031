"""Natural Korean narration via Google Cloud Text-to-Speech (Chirp 3 HD voices).

The API key is injected by the environment's network secret (header X-Goog-Api-Key
for texttospeech.googleapis.com), so no key appears here.

usage: python3 gtts_chirp.py <lines.json> <out_dir> [voice] [speaking_rate]
lines.json: {"01": "문장", ...}  -> out_dir/01.wav (24 kHz mono)
"""
import json, sys, base64, os, urllib.request

URL = 'https://texttospeech.googleapis.com/v1/text:synthesize'

def synth(text, voice='ko-KR-Chirp3-HD-Charon', rate=1.0):
    body = {
        'input': {'text': text},
        'voice': {'languageCode': 'ko-KR', 'name': voice},
        'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 24000, 'speakingRate': rate},
    }
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return base64.b64decode(json.load(r)['audioContent'])

if __name__ == '__main__':
    lines = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    voice = sys.argv[3] if len(sys.argv) > 3 else 'ko-KR-Chirp3-HD-Charon'
    rate = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    for k, text in lines.items():
        open(os.path.join(out, f'{k}.wav'), 'wb').write(synth(text, voice, rate))
        print(k, text)
