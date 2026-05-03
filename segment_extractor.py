import json
import os
import re
import anthropic
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
from transcriber import Segment

load_dotenv(Path(__file__).parent / ".env", override=True)


@dataclass
class ShortSegment:
    title: str
    start: float
    end: float
    reason: str


def _parse_json_response(raw: str) -> list[dict]:
    """マークダウンコードブロックを除去してJSONをパース"""
    text = raw.strip()

    # ```json ... ``` または ``` ... ``` を除去
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()

    if not text:
        raise ValueError("APIレスポンスが空です")

    return json.loads(text)


def extract_segments(
    segments: list[Segment],
    video_title: str,
    max_segments: int = 5,
) -> list[ShortSegment]:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY が設定されていません")

    client = anthropic.Anthropic(api_key=api_key)

    transcript = "\n".join(
        f"[{seg.start:.1f}s - {seg.end:.1f}s] {seg.text}" for seg in segments
    )

    prompt = f"""以下はYouTube動画「{video_title}」の文字起こしです。

{transcript}

この動画からYouTubeショート（60秒以内）として切り出すのに最適な見どころを{max_segments}箇所選んでください。

条件：
- 各セグメントは30〜60秒程度
- 単体で完結している内容
- 視聴者が興味を持ちやすい部分

必ずJSON配列のみを返してください（説明文・コードブロック不要）：
[
  {{
    "title": "セグメントのタイトル（20文字以内）",
    "start": 開始秒数（数値）,
    "end": 終了秒数（数値）,
    "reason": "選んだ理由（50文字以内）"
  }}
]"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text
    data = _parse_json_response(raw)

    return [
        ShortSegment(
            title=item["title"],
            start=float(item["start"]),
            end=float(item["end"]),
            reason=item["reason"],
        )
        for item in data
    ]
