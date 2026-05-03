import os
from datetime import datetime, timedelta
from googleapiclient.discovery import build


def search_cc_ai_videos(api_key: str, max_results: int = 5, min_views: int = 1000) -> list[dict]:
    """CreativeCommons AI動画を再生数順で検索して返す"""
    youtube = build("youtube", "v3", developerKey=api_key)

    published_after = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")

    search_response = youtube.search().list(
        q="AI ChatGPT artificial intelligence machine learning",
        part="snippet",
        type="video",
        videoLicense="creativeCommon",
        publishedAfter=published_after,
        order="viewCount",
        maxResults=20,
    ).execute()

    video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]
    if not video_ids:
        return []

    videos_response = youtube.videos().list(
        part="statistics,snippet,contentDetails",
        id=",".join(video_ids),
    ).execute()

    results = []
    for item in videos_response.get("items", []):
        view_count = int(item["statistics"].get("viewCount", 0))
        if view_count >= min_views:
            results.append({
                "id": item["id"],
                "url": f"https://www.youtube.com/watch?v={item['id']}",
                "title": item["snippet"]["title"],
                "channel": item["snippet"]["channelTitle"],
                "views": view_count,
            })

    results.sort(key=lambda x: x["views"], reverse=True)
    return results[:max_results]
