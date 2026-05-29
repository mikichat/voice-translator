"""번역 로직 (다중 언어 → 한국어)"""
from .minimax_client import MinimaxClient


# 언어 코드 매핑
LANG_MAP = {
    "zh": "Chinese",
    "en": "English",
    "ja": "Japanese",
    "ko": "Korean",
}


class Translator:
    """입력 언어 자동 감지 → 한국어 번역"""

    def __init__(self, client: MinimaxClient):
        self.client = client

    def detect_and_translate(self, audio_bytes: bytes) -> dict:
        """오디오 → 원문 텍스트 → 한국어 번역"""
        # 1) STT (자동 언어 감지)
        original = self.client.speech_to_text(audio_bytes, language="auto")
        if not original.strip():
            return {"original": "", "lang": None, "korean": ""}

        # 2) 언어 감지 (간단 휴리스틱)
        lang = self._detect_lang(original)

        # 3) 한국어 번역
        korean = self._translate_to_korean(original, lang)

        return {"original": original, "lang": lang, "korean": korean}

    def _detect_lang(self, text: str) -> str:
        """간단 언어 감지 (한글/한자/영어 판별)"""
        if any("\u4e00" <= c <= "\u9fff" for c in text):
            return "zh"
        if any("\u3040" <= c <= "\u30ff" for c in text):
            return "ja"
        return "en"

    def _translate_to_korean(self, text: str, src_lang: str) -> str:
        """Minimax 번역 API로 한국어 번역"""
        # Minimax 번역 endpoint가 없다면 text-to-text 모델 사용
        payload = {
            "model": "chat-01",
            "messages": [
                {
                    "role": "system",
                    "content": f"Translate the following {LANG_MAP[src_lang]} text to Korean. Only respond with the Korean translation, nothing else.",
                },
                {"role": "user", "content": text},
            ],
            "temperature": 0.3,
        }
        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Content-Type": "application/json",
        }
        import requests
        resp = requests.post(
            "https://api.minimax.chat/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
