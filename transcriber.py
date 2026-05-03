from faster_whisper import WhisperModel
from dataclasses import dataclass


@dataclass
class Segment:
    start: float
    end: float
    text: str


def transcribe(video_path: str, model_size: str = "base") -> list[Segment]:
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(video_path, beam_size=5)

    return [
        Segment(start=seg.start, end=seg.end, text=seg.text.strip())
        for seg in segments
    ]


def segments_to_text(segments: list[Segment]) -> str:
    lines = []
    for seg in segments:
        start = _format_time(seg.start)
        end = _format_time(seg.end)
        lines.append(f"[{start} --> {end}] {seg.text}")
    return "\n".join(lines)


def _format_time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"
