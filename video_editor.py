import ffmpeg
from pathlib import Path
from transcriber import Segment


def create_short(
    input_path: str,
    output_path: str,
    start: float,
    end: float,
    segments: list[Segment],
) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    subtitle_segments = [
        seg for seg in segments
        if seg.start >= start and seg.end <= end + 1
    ]

    srt_path = output_path.replace(".mp4", ".srt")
    _write_srt(subtitle_segments, srt_path, offset=start)

    try:
        _encode_with_subtitles(input_path, output_path, start, end, srt_path)
    except Exception:
        _encode_without_subtitles(input_path, output_path, start, end)
    finally:
        if Path(srt_path).exists():
            Path(srt_path).unlink()

    return output_path


def _encode_with_subtitles(
    input_path: str,
    output_path: str,
    start: float,
    end: float,
    srt_path: str,
) -> None:
    duration = end - start

    video = ffmpeg.input(input_path, ss=start, t=duration)
    video_stream = video.video
    audio_stream = video.audio

    width, height = _get_dimensions(input_path)
    target_w, target_h = _crop_to_vertical(width, height)

    video_stream = video_stream.filter(
        "crop", target_w, target_h,
        (width - target_w) / 2, (height - target_h) / 2
    ).filter("scale", 1080, 1920)

    video_stream = video_stream.filter(
        "subtitles",
        srt_path,
        force_style="FontSize=20,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=2",
    )

    ffmpeg.output(
        video_stream, audio_stream, output_path,
        vcodec="libx264", acodec="aac",
        crf=23, preset="fast",
    ).overwrite_output().run(quiet=True)


def _encode_without_subtitles(
    input_path: str,
    output_path: str,
    start: float,
    end: float,
) -> None:
    duration = end - start
    width, height = _get_dimensions(input_path)
    target_w, target_h = _crop_to_vertical(width, height)

    video = ffmpeg.input(input_path, ss=start, t=duration)
    (
        video.video
        .filter("crop", target_w, target_h, (width - target_w) / 2, (height - target_h) / 2)
        .filter("scale", 1080, 1920)
        .output(video.audio, output_path, vcodec="libx264", acodec="aac", crf=23, preset="fast")
        .overwrite_output()
        .run(quiet=True)
    )


def _get_dimensions(video_path: str) -> tuple[int, int]:
    probe = ffmpeg.probe(video_path)
    video_stream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    return int(video_stream["width"]), int(video_stream["height"])


def _crop_to_vertical(width: int, height: int) -> tuple[int, int]:
    target_ratio = 9 / 16
    if width / height > target_ratio:
        return int(height * target_ratio), height
    return width, int(width / target_ratio)


def _write_srt(segments: list[Segment], path: str, offset: float = 0.0) -> None:
    lines = []
    for i, seg in enumerate(segments, 1):
        start = _srt_time(seg.start - offset)
        end = _srt_time(seg.end - offset)
        lines.append(f"{i}\n{start} --> {end}\n{seg.text}\n")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def _srt_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
