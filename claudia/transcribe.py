import asyncio
from pathlib import Path


class Transcriber:
    """Local speech-to-text via faster-whisper. Model loads lazily on first use."""

    def __init__(self, model_size: str):
        self.model_size = model_size
        self._model = None
        self._lock = asyncio.Lock()

    def _load(self):
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
        return self._model

    def _transcribe_sync(self, path: Path) -> str:
        model = self._load()
        segments, _info = model.transcribe(str(path), language=None, vad_filter=True)
        return " ".join(s.text.strip() for s in segments).strip()

    async def transcribe(self, path: Path) -> str:
        # Whisper is CPU-bound; serialize and run off the event loop.
        async with self._lock:
            return await asyncio.to_thread(self._transcribe_sync, path)
