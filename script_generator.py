import os
import json
import re
import anthropic
from dataclasses import dataclass


@dataclass
class ShortScript:
    topic: str
    title: str          # YouTube動画タイトル（SEO最適化）
    hook: str           # 冒頭フック（5秒）
    points: list[str]   # 本編ポイント（3〜4個）
    cta: str            # 締め（5秒）

    @property
    def full_text(self) -> str:
        return " ".join([self.hook] + self.points + [self.cta])

    @property
    def segments(self) -> list[str]:
        return [self.hook] + self.points + [self.cta]


def generate_script(trending_titles: list[str]) -> ShortScript:
    """トレンドタイトルを参考にオリジナル60秒ショートのスクリプトを生成"""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    titles_text = "\n".join(f"- {t}" for t in trending_titles)

    prompt = f"""以下は今週バズっているAI関連YouTube動画のタイトルです：

{titles_text}

このトレンドを参考に、YouTubeショート（60秒）用のオリジナル日本語スクリプトを作成してください。

要件：
- 視聴者：AIに興味のある一般日本人（20〜40代）
- 冒頭フック：視聴者が思わず止まる衝撃的な1文（20〜30文字）
- 本編ポイント：3〜4つの具体的な内容（各40〜60文字）
- 締め：フォロー・いいねを促す1文（20〜30文字）
- 全体で読み上げ約60秒（250〜300文字）
- テンポよく、難しい専門用語は使わない

以下のJSON形式のみで返してください（説明文不要）：
{{
  "topic": "動画テーマ（15文字以内）",
  "title": "YouTube動画タイトル（30文字以内、#Shorts含む）",
  "hook": "冒頭フック文",
  "points": ["ポイント1", "ポイント2", "ポイント3"],
  "cta": "締めの一言"
}}"""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    data = json.loads(raw)

    return ShortScript(
        topic=data["topic"],
        title=data["title"],
        hook=data["hook"],
        points=data["points"],
        cta=data["cta"],
    )
