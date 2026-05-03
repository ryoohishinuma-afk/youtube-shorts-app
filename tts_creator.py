import asyncio
import edge_tts
from pathlib import Path

VOICE = "ja-JP-NanamiNeural"   # 女性ナチュラル（変えたければ ja-JP-KeitaNeural も可）
RATE = "+10%"                   # 読み上げ速度（少し速め）


async def _synthesize(text: str, output_path: str) -> None:
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
    await communicate.save(output_path)


def create_audio(text: str, output_path: str) -> str:
    """テキストをTTS音声ファイル（mp3）に変換して保存"""
    asyncio.run(_synthesize(text, output_path))
    return output_path
