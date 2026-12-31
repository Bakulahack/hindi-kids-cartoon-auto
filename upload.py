
import os
import glob
import sys
import json

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

CLIENT_ID = os.environ["YOUTUBE_CLIENT_ID"]
CLIENT_SECRET = os.environ["YOUTUBE_CLIENT_SECRET"]
REFRESH_TOKEN = os.environ["YOUTUBE_REFRESH_TOKEN"]

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def find_video():
    files = glob.glob("videos/*.mp4")

    if not files:
        files = glob.glob("**/*.mp4", recursive=True)

    if not files:
        raise FileNotFoundError("No MP4 video found!")

    return max(files, key=os.path.getmtime)


def find_metadata():
    files = glob.glob("stories/metadata_*.json")

    if not files:
        raise FileNotFoundError("SEO metadata file not found!")

    return max(files, key=os.path.getmtime)


def load_metadata():
    metadata_file = find_metadata()

    with open(metadata_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    title = str(data["title"]).strip()[:100]
    description = str(data["description"]).strip()

    hashtags = data.get("hashtags", [])
    tags = data.get("tags", [])

    hashtags = [
        str(tag).strip()
        for tag in hashtags
        if str(tag).strip().startswith("#")
    ][:15]

    tags = [
        str(tag).strip()
        for tag in tags
        if str(tag).strip()
    ]

    hashtag_text = " ".join(hashtags)

    if hashtag_text:
        description += "\n\n" + hashtag_text

    # YouTube video tags: combined length limited to 500 characters
    final_tags = []
    total_length = 0

    for tag in tags:
        if total_length + len(tag) + 1 <= 500:
            final_tags.append(tag)
            total_length += len(tag) + 1

    return title, description[:5000], final_tags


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

    title, description, tags = load_metadata()

    print("VIDEO:", video_path)
    print("TITLE:", title)
    print("TAGS:", tags)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "27",
            "tags": tags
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
                "Upload progress:",
                int(status.progress() * 100),
                "%"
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
