"""
YouTube OAuth2のRefresh Tokenを取得する一回限りのスクリプト。
Google Cloud ConsoleでOAuthクライアントID（デスクトップアプリ）を作成後に実行。

使い方:
    python get_refresh_token.py
"""
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main():
    client_id = input("YOUTUBE_CLIENT_ID を入力: ").strip()
    client_secret = input("YOUTUBE_CLIENT_SECRET を入力: ").strip()

    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"],
        }
    }

    flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
    credentials = flow.run_local_server(port=0)

    print("\n" + "=" * 50)
    print("取得完了！以下を .env に追加してください：")
    print("=" * 50)
    print(f"YOUTUBE_CLIENT_ID={client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={credentials.refresh_token}")


if __name__ == "__main__":
    main()
