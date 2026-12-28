
import os
import json
import urllib.request
from datetime import datetime

API_KEY = os.environ.get("GEMINI_API_KEY")

def generate_story():
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    prompt = """
    बच्चों के लिए एक बिल्कुल नई, मजेदार और शिक्षाप्रद हिंदी
    कार्टून कहानी लिखो।

    अवधि: लगभग 10 मिनट की आवाज़ के लिए।
    भाषा: आसान हिंदी।
    पात्र: प्यारे और याद रहने वाले काल्पनिक पात्र।
    कहानी में शुरुआत, रोमांच, समस्या का समाधान और अच्छी सीख हो।
    हिंसा, डरावने दृश्य और अनुचित सामग्री न हो।
    केवल पूरी कहानी और पात्रों के संवाद लिखो।
    """

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-2.5-flash:generateContent?key=" + API_KEY
    )

    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    story = result["candidates"][0]["content"]["parts"][0]["text"]

    os.makedirs("stories", exist_ok=True)
    filename = datetime.now().strftime("stories/story_%Y%m%d_%H%M%S.txt")

    with open(filename, "w", encoding="utf-8") as file:
        file.write(story)

    print("Hindi cartoon story created:", filename)

if __name__ == "__main__":
    generate_story()
