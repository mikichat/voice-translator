"""Minimax API 클라이언트 (STT + TTS)"""
import os
import requests
import io
from dotenv import load_dotenv

load_dotenv()


class MinimaxClient:
    BASE_URL = "https://api.minimax.chat/v1"

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY", "")
        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY 필요")

    # ── STT ────────────────────────────────────────────────
    def speech_to_text(self, audio_bytes: bytes, language: str = "auto") -> str:
        """오디오 바이트 → 텍스트 (음성 인식)"""
        files = {"file": ("audio.wav", io.BytesIO(audio_bytes), "audio/wav")}
        data = {"model": "speech-01", "language_boost": language}
        headers = {"Authorization": f"Bearer {self.api_key}"}

        resp = requests.post(
            f"{self.BASE_URL}/speech/recognize",
            files=files,
            data=data,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        result = resp.json()
        return result.get("data", {}).get("text", "")

    # ── TTS ────────────────────────────────────────────────
    def text_to_speech(
        self,
        text: str,
        voice_id: str = "male-qn-qingse",
        speed: float = 1.0,
    ) -> bytes:
        """한국어 텍스트 → 음성 바이트"""
        payload = {
            "model": "speech-02-turbo",
            "text": text,
            "stream": False,
            "voice_setting": {
                "voice_id": voice_id,
                "speed": speed,
                "pitch": 0,
                "volume": 0,
            },
            "audio_setting": {
                "sample_rate": 16000,
                "bitrate": 128000,
                "format": "wav",
            },
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        resp = requests.post(
            f"{self.BASE_URL}/t2a_v2",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        result = resp.json()
        audio_url = result.get("data", {}).get("audio_file", {}).get("audio_id")
        if not audio_url:
            return b""

        # 오디오 다운로드
        audio_resp = requests.get(audio_url, timeout=30)
        audio_resp.raise_for_status()
        return audio_resp.content
