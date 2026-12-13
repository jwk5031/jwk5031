# 조선시대에 배달앱이 있었다면? (만약에 시리즈 #1)

- `joseon-delivery.mp4`: 업로드용 완성본 (1080x1920, 30fps, 37초, 내레이션, 배경음악, 효과음 포함)
- `scene.html`: 장면 애니메이션 (SVG, 시간 t로 그림)
- `audio.py`: 배경음악(5음계 가야금 느낌과 장구 장단), 효과음, 내레이션 믹스 (말할 때 음악 볼륨 자동으로 낮춤)
- `voice/`: 내레이션 12줄 (오픈소스 한국어 TTS mimic3 KSS 음성 + espeak-ng 발음 변환). `pick.py`가 줄마다 여러 번 합성하고 음성 인식으로 가장 또렷한 것을 고름
- `render.js`: Playwright로 프레임을 캡처하고 ffmpeg로 인코딩

다시 만들기:
    python3 audio.py && node render.js

폰트: Black Han Sans, Do Hyeon (SIL Open Font License)

## 업로드 정보
제목: 조선시대에 배달앱이 있었다면? 🐎 #shorts
설명: 국밥 하나 시켰을 뿐인데… 사흘 걸려 도착한 국밥의 운명은?
다음 편으로 보고 싶은 시대를 댓글로 골라주세요! (1 고려시대 회사원 / 2 2100년 서울 / 3 공룡시대 택배)
해시태그: #shorts #만약에 #조선시대 #배달앱 #사극 #애니메이션
