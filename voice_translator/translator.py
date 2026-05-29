"""번역 로직 (다중 언어 → 한국어)"""
import subprocess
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
        """mmx CLI로 한국어 번역"""
        prompt = f"Translate the following {LANG_MAP[src_lang]} text to Korean. Only respond with the Korean translation, nothing else.\n\n{text}"
        result = subprocess.run(
            ["mmx", "text", "chat", "--message", prompt],
            capture_output=True,
            text=True,
            timeout=30,
        )
        result.check_returncode()
        return result.stdout.strip()
