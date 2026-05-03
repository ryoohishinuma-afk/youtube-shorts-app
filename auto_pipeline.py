"""
AIトレンドを自動でYouTube Shortsにするパイプライン。

使い方:
    python auto_pipeline.py
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env", override=True)

from trend_searcher import get_trending_ai_topics
from script_generator import generate_script
from tts_creator import create_audio
from shorts_creator import create_short_video
from youtube_uploader import upload_short


def run():
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        print("YOUTUBE_API_KEY が設定されていません")
        return

    output_dir = BASE_DIR / "outputs"
    output_dir.mkdir(exist_ok=True)

    # 1. トレンドトピックを取得
    print("トレンドAIトピックを検索中...")
    trending_titles = get_trending_ai_topics(api_key, n=10)
    if not trending_titles:
        print("トレンド情報が取得できませんでした")
        return
    print(f"取得: {len(trending_titles)}件のトレンド")

    # 2. Claudeでスクリプト生成
    print("スクリプト生成中...")
    script = generate_script(trending_titles)
    print(f"トピック: {script.topic}")
    print(f"タイトル: {script.title}")
    print(f"フック: {script.hook}")

    # 3. TTS音声生成
    audio_path = str(output_dir / "tts_output.mp3")
    print("音声生成中（TTS）...")
    create_audio(script.full_text, audio_path)

    # 4. 動画生成
    video_path = str(output_dir / "shorts_output.mp4")
    print("動画生成中...")
    create_short_video(script, audio_path, video_path)

    # 5. YouTubeにアップロード
    print("YouTubeにアップロード中...")
    description = (
        f"{script.hook}\n\n"
        f"{''.join(chr(10) + p for p in script.points)}\n\n"
        "#AI #人工知能 #ChatGPT #Shorts #AI解説"
    )
    video_id = upload_short(video_path, script.title, description)
    print(f"完了: https://youtube.com/shorts/{video_id}")


if __name__ == "__main__":
    run()
