import os
from datetime import datetime, timedelta, timezone
from googleapiclient.discovery import build


def get_trending_ai_topics(api_key: str, n: int = 5) -> list[str]:
    """直近7日のバズってるAI動画タイトルからトレンドトピックを抽出して返す"""
    youtube = build("youtube", "v3", developerKey=api_key)

    published_after = (
        datetime.now(timezone.utc) - timedelta(days=7)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    resp = youtube.search().list(
        q="AI ChatGPT Claude Gemini 人工知能",
        part="snippet",
        type="video",
        publishedAfter=published_after,
        order="viewCount",
        maxResults=20,
    ).execute()

    titles = [
        item["snippet"]["title"]
        for item in resp.get("items", [])
    ]

    # ビデオIDで再生数を取得してトップNに絞る
    ids = [item["id"]["videoId"] for item in resp.get("items", [])]
    if not ids:
        return []

    videos_resp = youtube.videos().list(
        part="statistics,snippet",
        id=",".join(ids),
    ).execute()

    ranked = sorted(
        videos_resp.get("items", []),
        key=lambda x: int(x["statistics"].get("viewCount", 0)),
        reverse=True,
    )

    return [item["snippet"]["title"] for item in ranked[:n]]
