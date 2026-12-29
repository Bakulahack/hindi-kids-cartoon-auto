
import os
import json
import urllib.request
import urllib.error
import time
from datetime import datetime

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"

def generate_story():
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    prompt = """
तुम 4 से 8 साल के बच्चों के लिए एक मजेदार और अनुभवी शिक्षक हो।

हिंदी में बच्चों के लिए लगभग 10 मिनट का शैक्षिक कार्टून वीडियो लिखो।

हर दिन इनमें से कोई एक नया विषय चुनो:
1. हिंदी वर्णमाला और शब्द
2. English alphabet और आसान शब्द
3. 1 से 100 तक गिनती
4. जोड़ और घटाव
5. जानवर और उनके बच्चे
6. पेड़-पौधे और प्रकृति
7. सौरमंडल और विज्ञान
8. शरीर के अंग
9. अच्छी आदतें और स्वच्छता
10. सामान्य ज्ञान

वीडियो का ढाँचा:

1. एक आकर्षक शीर्षक।
2. बच्चों को कहानी के माध्यम से विषय समझाओ।
3. आसान भाषा में उदाहरण दो।
4. रोजमर्रा की जिंदगी से जोड़कर समझाओ।
5. बीच-बीच में बच्चों से सवाल पूछो।
6. अंत में 5 सवालों का क्विज़ दो।
7. क्विज़ के बाद सभी सही जवाब बताओ।
8. अंत में बच्चों को अगला वीडियो देखने के लिए प्रेरित करो।

नियम:
- भाषा बहुत आसान और शुद्ध हिंदी हो।
- कहानी मजेदार, रोचक और शिक्षाप्रद हो।
- गलत जानकारी बिल्कुल मत देना।
- एक ही विषय को अच्छी तरह समझाना।
- बच्चों को प्यार से संबोधित करना।
- वीडियो की स्क्रिप्ट पर्याप्त लंबी हो।
- कोई हिंसा या डरावनी बात नहीं हो।

सिर्फ वीडियो की पूरी स्क्रिप्ट लिखो।
"""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + MODEL
        + ":generateContent?key="
        + API_KEY
    )

    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.8,
            "maxOutputTokens": 8192
        }
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

            story = result["candidates"][0]["content"]["parts"][0]["text"]

            if len(story.strip()) < 500:
                raise RuntimeError("Generated lesson is too short")

            os.makedirs("stories", exist_ok=True)

            filename = datetime.now().strftime(
                "stories/lesson_%Y%m%d_%H%M%S.txt"
            )

            with open(filename, "w", encoding="utf-8") as file:
                file.write(story)

            print("शैक्षिक वीडियो की स्क्रिप्ट तैयार:", filename)
            print(story[:500])
            return

        except urllib.error.HTTPError as error:
            print("Gemini API error:", error.code)

            if error.code not in (429, 500, 502, 503, 504):
                raise

            if attempt == 2:
                raise

            time.sleep(20)

    raise RuntimeError("Story generation failed")


if __name__ == "__main__":
    generate_story()
