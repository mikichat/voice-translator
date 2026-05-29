# Voice Translator (JP-KR Simultaneous Interpreter)

**목표:** PC 사운드(중국어/영어/일본어) → 한국어 음성 실시간 동시번역
**언어:** Python 3.12+
**OS:** Windows 11
**UI:** TUI (Textual)

## 실행 방법

### 1. Python 3.12 설치
https://www.python.org/downloads/ 에서 Python 3.12 설치

### 2. 가상환경 생성 & 활성화

**PowerShell / cmd:**
```bash
cd voice-translator
python -m venv venv
venv\Scripts\activate
```

**Git Bash / WSL:**
```bash
cd voice-translator
python -m venv venv
source venv/Scripts/activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. 환경변수 설정
`.env` 파일 생성:
```
MINIMAX_API_KEY=your_api_key_here
```

### 5. 실행
```bash
python -m voice_translator
```

## Minimax API 연동
- STT: 음성 → 텍스트
- TTS: 한국어 텍스트 → 음성

## 단축키
| 키 | 기능 |
|---|---|
| `s` | 시작/중지 토글 |
| `r` | 입력 언어 순회 (auto→zh→en→ja) |
| `q` | 종료 |
