
import os
import glob
import sys
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

CLIENT_ID = os.environ["YOUTUBE_CLIENT_ID"]
CLIENT_SECRET = os.environ["YOUTUBE_CLIENT_SECRET"]
REFRESH_TOKEN = os.environ["YOUTUBE_REFRESH_TOKEN"]

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def find_video():
    files = glob.glob("**/*.mp4", recursive=True)

    if not files:
        raise FileNotFoundError("No MP4 video found!")

    return max(files, key=os.path.getmtime)


def upload_video():
    credentials = Credentials(
        token=None,
        refresh_token=REFRESH_TOKEN,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        scopes=SCOPES
    )

    credentials.refresh(Request())

    youtube = build(
        "youtube",
        "v3",
        credentials=credentials
    )

    video_path = find_video()

    title = os.environ.get(
        "VIDEO_TITLE",
        "Hindi Kids Cartoon | Educational Story"
    )

    description = os.environ.get(
        "VIDEO_DESCRIPTION",
        "बच्चों के लिए मजेदार हिंदी एजुकेशनल कार्टून।"
    )

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "27",
            "tags": [
                "Hindi Cartoon",
                "Kids Learning",
                "Educational Video"
            ]
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": True
        }
    }

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = None

    while response is None:
        status, response = request.next_chunk()

        if status:
            print(
                f"Upload progress: {int(status.progress() * 100)}%"
            )

    print("UPLOAD SUCCESSFUL!")
    print("Video ID:", response["id"])
    print(
        "YouTube URL: https://www.youtube.com/watch?v="
        + response["id"]
    )


if __name__ == "__main__":
    try:
        upload_video()
    except Exception as error:
        print("UPLOAD FAILED:", str(error))
        sys.exit(1)
