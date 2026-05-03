import yt_dlp
from pathlib import Path

BASE_DIR = Path(__file__).parent


def download_video(url: str, output_dir: str = "downloads") -> str:
    abs_output_dir = BASE_DIR / output_dir
    abs_output_dir.mkdir(exist_ok=True)

    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": str(abs_output_dir / "%(id)s.%(ext)s"),
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info["id"]
        return str(abs_output_dir / f"{video_id}.mp4")


def get_video_info(url: str) -> dict:
    ydl_opts = {"quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "title": info.get("title", ""),
            "duration": info.get("duration", 0),
            "description": info.get("description", ""),
        }
