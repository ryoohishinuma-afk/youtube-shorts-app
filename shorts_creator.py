import subprocess
import json
import textwrap
import shutil
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from script_generator import ShortScript

WIDTH, HEIGHT = 1080, 1920
BG_COLOR = (13, 17, 23)       # ダーク背景
TEXT_COLOR = (255, 255, 255)  # 白文字
ACCENT_COLOR = (79, 142, 247) # アクセントブルー
FONT_SIZE = 52
MAX_CHARS_PER_LINE = 20       # 1行の最大文字数


def get_audio_duration(audio_path: str) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", audio_path],
        capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    return float(info["streams"][0]["duration"])


def _get_font(size: int) -> ImageFont.ImageFont:
    """日本語フォントを取得（見つからなければデフォルト）"""
    font_candidates = [
        "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode MS.ttf",
    ]
    for path in font_candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _create_frame(text: str, width: int = WIDTH, height: int = HEIGHT) -> Image.Image:
    """テキスト入り縦型画像を生成"""
    img = Image.new("RGB", (width, height), BG_COLOR)
    draw = ImageDraw.Draw(img)
    font = _get_font(FONT_SIZE)
    small_font = _get_font(32)

    # テキストを折り返し
    wrapped = textwrap.fill(text, width=MAX_CHARS_PER_LINE)
    lines = wrapped.split("\n")

    # テキスト全体の高さを計算して中央配置
    line_h = FONT_SIZE + 16
    total_h = line_h * len(lines)
    y_start = (height - total_h) // 2

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x = (width - text_w) // 2
        y = y_start + i * line_h

        # 影（可読性向上）
        draw.text((x + 3, y + 3), line, font=font, fill=(0, 0, 0))
        draw.text((x, y), line, font=font, fill=TEXT_COLOR)

    # 下部に装飾ライン
    draw.rectangle([(0, height - 12), (width, height)], fill=ACCENT_COLOR)

    return img


def create_short_video(script: ShortScript, audio_path: str, output_path: str) -> str:
    """音声 + スクリプト → 縦型ショート動画を生成"""
    duration = get_audio_duration(audio_path)
    segments = script.segments
    interval = duration / len(segments)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # 各セグメントの画像を生成
        frame_paths = []
        for i, text in enumerate(segments):
            img = _create_frame(text)
            img_path = tmp / f"frame_{i:03d}.png"
            img.save(img_path)
            frame_paths.append(img_path)

        # ffmpeg concat用のinput.txtを生成
        concat_txt = tmp / "input.txt"
        lines = []
        for img_path in frame_paths:
            lines.append(f"file '{img_path}'")
            lines.append(f"duration {interval:.3f}")
        # 最後のフレームを1フレーム追加（ffmpeg concat用）
        lines.append(f"file '{frame_paths[-1]}'")
        concat_txt.write_text("\n".join(lines))

        # 音声もtmpにコピー
        tmp_audio = tmp / "audio.mp3"
        shutil.copy(audio_path, tmp_audio)
        tmp_output = tmp / "out.mp4"

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(tmp_audio),
            "-vf", f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
                   f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=0d1117",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-shortest",
            str(tmp_output),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg error:\n{result.stderr[-800:]}")

        shutil.copy(tmp_output, output_path)

    return output_path
