
import os
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.8-flash"

PROMPT = """
बच्चों के लिए एक बिल्कुल नई, मजेदार और शिक्षाप्रद हिंदी
कार्टून कहानी लिखो।

अवधि: लगभग 10 मिनट की आवाज़ के लिए।
भाषा: आसान हिंदी।
पात्र: प्यारे और याद रहने वाले काल्पनिक पात्र।
कहानी में शुरुआत, रोमांच, समस्या का समाधान और अच्छी सीख हो।
हिंसा, डरावने दृश्य और अनुचित सामग्री न हो।
केवल पूरी कहानी और पात्रों के संवाद लिखो।
"""

def generate_story():
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY सेट नहीं है")

    url = (
        f"https://generativelanguage.googleapis.com/"
        f"v1beta/models/{MODEL}:generateContent"
    )

    payload = {
        "contents": [{
            "parts": [{"text": PROMPT}]
        }],
        "generationConfig": {
            "temperature": 0.8,
            "maxOutputTokens": 8192
        }
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        story = result["candidates"][0]["content"]["parts"][0]["text"]

        folder = Path("stories")
        folder.mkdir(parents=True, exist_ok=True)

        filename = datetime.now(timezone.utc).strftime(
            "story_%Y%m%d_%H%M%S.txt"
        )

        (folder / filename).write_text(story, encoding="utf-8")

        print("कहानी सफलतापूर्वक सेव हो गई:", filename)

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API Error: {details}") from error

if __name__ == "__main__":
    generate_story()

     

    