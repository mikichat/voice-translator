"""PC 오디오 캡처 모듈"""
import sounddevice as sd
import numpy as np
from dataclasses import dataclass


@dataclass
class AudioConfig:
    samplerate: int = 16000
    channels: int = 1
    dtype: str = "int16"
    chunk_seconds: float = 3.0

    @property
    def chunk_samples(self) -> int:
        return int(self.samplerate * self.chunk_seconds)


class AudioCapture:
    """PC 사운드 캡처 (멀티 языках 음성 인식 대상)"""

    def __init__(self, config: AudioConfig | None = None):
        self.config = config or AudioConfig()
        self._stream: sd.InputStream | None = None
        self._buffer = b""

    def start(self):
        """캡처 시작"""
        self._stream = sd.InputStream(
            samplerate=self.config.samplerate,
            channels=self.config.channels,
            dtype=self.config.dtype,
            blocksize=self.config.chunk_samples,
        )
        self._stream.start()

    def read(self) -> bytes:
        """현재 chunk의 오디오 바이트 반환"""
        if self._stream is None:
            raise RuntimeError("start() 먼저 호출 필요")
        data, _ = self._stream.read(self.config.chunk_samples)
        return data.tobytes()

    def stop(self):
        """캡처 중지"""
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
