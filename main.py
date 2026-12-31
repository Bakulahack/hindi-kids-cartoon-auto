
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
तुम एक अनुभवी हिंदी बच्चों के शिक्षक और YouTube SEO विशेषज्ञ हो।

4 से 8 साल के बच्चों के लिए लगभग 10 मिनट के मजेदार,
शिक्षाप्रद और रोचक हिंदी कार्टून वीडियो की सामग्री बनाओ।

हर बार इनमें से एक नया विषय चुनो:
1. हिंदी वर्णमाला
2. English alphabet
3. गिनती
4. जोड़ और घटाव
5. जानवर और उनके बच्चे
6. पेड़-पौधे और प्रकृति
7. सौरमंडल और विज्ञान
8. शरीर के अंग
9. अच्छी आदतें और स्वच्छता
10. सामान्य ज्ञान

स्क्रिप्ट में शामिल करो:
- मजेदार शुरुआत
- कहानी के माध्यम से पढ़ाई
- आसान उदाहरण
- बच्चों से सवाल
- 5 सवालों का क्विज
- क्विज के सही जवाब
- प्यारा समापन

भाषा आसान और शुद्ध हिंदी हो।
गलत जानकारी, हिंसा और डरावनी बातें न हों।
स्क्रिप्ट पर्याप्त लंबी हो।

YouTube SEO भी तैयार करो:

1. title: आकर्षक और सही हिंदी YouTube टाइटल।
2. description: वीडियो का विस्तृत हिंदी डिस्क्रिप्शन।
3. hashtags: 10 से 15 प्रासंगिक हैशटैग।
4. tags: 15 से 20 प्रासंगिक YouTube टैग।
5. keywords: वीडियो के विषय से जुड़े कीवर्ड।

ट्रेंडिंग होने का झूठा दावा मत करना।
असंबंधित या भ्रामक टैग मत देना।

केवल इस JSON संरचना में जवाब दो:

{
  "title": "वीडियो का शीर्षक",
  "description": "वीडियो का विवरण",
  "hashtags": ["#HindiCartoon"],
  "tags": ["Hindi Cartoon"],
  "keywords": ["बच्चों की पढ़ाई"],
  "script": "यहाँ पूरी वीडियो स्क्रिप्ट"
}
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
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json"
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
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            content = result["candidates"][0]["content"]["parts"][0]["text"]
            lesson = json.loads(content)

            required = [
                "title", "description", "hashtags",
                "tags", "keywords", "script"
            ]

            for field in required:
                if field not in lesson:
                    raise RuntimeError("Missing field: " + field)

            if len(lesson["script"].strip()) < 500:
                raise RuntimeError("Generated lesson is too short")

            os.makedirs("stories", exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            story_file = f"stories/lesson_{timestamp}.txt"
            metadata_file = f"stories/metadata_{timestamp}.json"

            with open(story_file, "w", encoding="utf-8") as file:
                file.write(lesson["script"])

            metadata = {
                "title": lesson["title"],
                "description": lesson["description"],
                "hashtags": lesson["hashtags"],
                "tags": lesson["tags"],
                "keywords": lesson["keywords"]
            }

            with open(metadata_file, "w", encoding="utf-8") as file:
                json.dump(metadata, file, ensure_ascii=False, indent=2)

            print("STORY GENERATED:", story_file)
            print("SEO METADATA GENERATED:", metadata_file)
            print("TITLE:", lesson["title"])
            print("HASHTAGS:", ", ".join(lesson["hashtags"]))
            print("TAGS:", ", ".join(lesson["tags"]))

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
