from abc import ABC, abstractmethod
from pathlib import Path


class BaseTTSProvider(ABC):
    @abstractmethod
    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        pass

    @abstractmethod
    def max_chunk_size(self) -> int:
        pass

    @abstractmethod
    def default_voice(self) -> str:
        pass

    @abstractmethod
    def available_voices(self) -> list[str]:
        pass

    def chunk_text(self, text: str) -> list[str]:
        chunk_size = self.max_chunk_size()
        words = text.split()
        chunks, current = [], []
        current_len = 0
        for word in words:
            if current_len + len(word) > chunk_size:
                chunks.append(" ".join(current))
                current, current_len = [], 0
            current.append(word)
            current_len += len(word) + 1
        if current:
            chunks.append(" ".join(current))
        return chunks

    def generate_audio(self, text: str, output_path: str, voice: str | None = None) -> str:
        voice = voice or self.default_voice()
        chunks = self.chunk_text(text)
        if not chunks:
            raise ValueError("No text to convert")

        audio_segments = []
        for i, chunk in enumerate(chunks):
            segment_path = f"{output_path}_chunk_{i}.mp3"
            self.generate_chunk(chunk, segment_path, voice)
            audio_segments.append(segment_path)

        if len(audio_segments) == 1:
            Path(audio_segments[0]).rename(output_path)
            return output_path

        return self._stitch_audio(audio_segments, output_path)

    def _stitch_audio(self, segments: list[str], output_path: str) -> str:
        import subprocess
        import tempfile

        # Write ffmpeg concat file list
        list_path = Path(tempfile.gettempdir()) / "amara_concat.txt"
        with open(list_path, "w") as f:
            for seg in segments:
                safe = str(Path(seg).resolve()).replace("\\", "/").replace("'", "'\\''")
                f.write(f"file '{safe}'\n")

        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
             "-i", str(list_path), "-c", "copy", output_path],
            capture_output=True, check=True,
        )

        list_path.unlink(missing_ok=True)
        for seg in segments:
            Path(seg).unlink(missing_ok=True)
        return output_path
