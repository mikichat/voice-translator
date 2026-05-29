"""TUI 앱 (Textual)"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Log, Button
from textual.binding import Binding
from textual.containers import Container, Horizontal
import threading

from .audio import AudioCapture, AudioConfig
from .translator import Translator
from .minimax_client import MinimaxClient


class TranslatorTUI(App):
    """간단한 동시통역 TUI"""

    TITLE = "🎙️ Voice Translator"
    SUB_TITLE = "PC Audio → Korean Speech"

    BINDINGS = [
        Binding("q", "quit", "종료", show=True),
        Binding("s", "toggle_start", "시작/중지", show=True),
        Binding("r", "toggle_lang", "언어순회", show=True),
    ]

    CSS = """
    Screen {
        background: #1e1e2e;
    }
    #status-bar {
        height: 3;
        background: #313244;
        dock: top;
    }
    #log-area {
        height: 1fr;
        border: solid #45475a;
    }
    #control-bar {
        height: 3;
        dock: bottom;
        background: #313244;
        align: center middle;
    }
    .label { color: #cdd6f4; }
    """

    def __init__(self):
        super().__init__()
        self.audio = AudioCapture()
        self.minimax = MinimaxClient()
        self.translator = Translator(self.minimax)
        self._capture_thread: threading.Thread | None = None
        self._running = False
        self._input_langs = ["auto", "zh", "en", "ja"]
        self._lang_idx = 0

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("🎙️ Voice Translator — PC Audio → Korean Speech", id="status-bar")
        yield Log(id="log-area")
        yield Container(
            Button("▶ 시작", id="btn-start", variant="success"),
            Button("⏹ 중지", id="btn-stop", variant="warning"),
            Button("✕ 종료", id="btn-quit", variant="error"),
            id="control-bar",
        )

    def on_mount(self) -> None:
        log = self.query_one("#log-area", Log)
        log.write_line("=== Voice Translator 시작 ===")
        log.write_line("'s' 또는 버튼으로 시작하세요")
        log.write_line("입력 언어: 자동 감지 (中国/English/日本語)")
        log.write_line("출력: 한국어 음성")
        log.write_line("------------------------------")

    # ── Actions ────────────────────────────────────────────
    def action_toggle_start(self) -> None:
        if self._running:
            self._stop_capture()
        else:
            self._start_capture()

    def action_toggle_lang(self) -> None:
        self._lang_idx = (self._lang_idx + 1) % len(self._input_langs)
        lang = self._input_langs[self._lang_idx]
        log = self.query_one("#log-area", Log)
        log.write_line(f"[lang] 입력 언어 → {lang}")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "btn-start":
                self._start_capture()
            case "btn-stop":
                self._stop_capture()
            case "btn-quit":
                self._running = False
                self.audio.stop()
                self.exit()

    # ── Capture Loop ────────────────────────────────────────
    def _start_capture(self):
        if self._running:
            return
        self._running = True
        self.audio.start()
        self._capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._capture_thread.start()
        log = self.query_one("#log-area", Log)
        log.write_line("[▶] 캡처 시작")

    def _stop_capture(self):
        self._running = False
        self.audio.stop()
        log = self.query_one("#log-area", Log)
        log.write_line("[⏹] 캡처 중지")

    def _capture_loop(self):
        import pygame
        pygame.mixer.init()
        while self._running:
            try:
                audio_bytes = self.audio.read()
                result = self.translator.detect_and_translate(audio_bytes)
                if not result["original"]:
                    continue

                # 로그 출력
                self._write_to_log(result)

                # 한국어 TTS
                tts_audio = self.minimax.text_to_speech(
                    result["korean"],
                    voice_id="female-tianmei",
                    speed=1.0,
                )
                if tts_audio:
                    self._play_audio(tts_audio, pygame)

            except Exception as e:
                self._write_to_log({"original": "", "lang": None, "korean": f"오류: {e}"})

    def _write_to_log(self, result: dict) -> None:
        log = self.query_one("#log-area", Log)
        lang_tag = result.get("lang", "?") or "?"
        log.write_line(f"[{lang_tag}] {result['original']}  →  {result['korean']}")

    @staticmethod
    def _play_audio(audio_bytes: bytes, pygame):
        import io
        audio_file = io.BytesIO(audio_bytes)
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()
