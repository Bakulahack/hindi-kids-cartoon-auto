
import subprocess
import textwrap
import asyncio
import json
import re
from pathlib import Path
from datetime import datetime

import edge_tts
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
VOICE = "hi-IN-SwaraNeural"
VOICE_RATE = "+0%"
VOICE_PITCH = "+0Hz"


def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def draw_center(draw, text, y, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    x = (WIDTH - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=font, fill=fill)


def make_scene(text, index, folder, title):
    colors = [
        (175, 220, 250),
        (180, 235, 190),
        (255, 215, 155),
        (220, 195, 245)
    ]

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        colors[index % len(colors)]
    )

    draw = ImageDraw.Draw(img)

    # Sun
    draw.ellipse(
        (1040, 35, 1160, 155),
        fill=(255, 215, 65)
    )

    # Ground
    draw.rectangle(
        (0, 560, WIDTH, HEIGHT),
        fill=(100, 185, 105)
    )

    # Heading
    draw.rounded_rectangle(
        (35, 20, 1245, 110),
        radius=25,
        fill=(255, 255, 255)
    )

    heading = title[:55]
    heading_font = get_font(35)

    draw_center(
        draw,
        heading,
        43,
        heading_font,
        (35, 75, 145)
    )

    # Educational illustration
    lower = text.lower()

    if any(w in lower for w in ["गिनती", "जोड़", "घटाव", "संख्या", "गणित"]):
        for i in range(5):
            x = 420 + i * 90
            draw.ellipse(
                (x, 190, x + 65, 255),
                fill=(240, 90 + i * 15, 75),
                outline=(100, 50, 30),
                width=3
            )

        draw_center(
            draw, "1 + 2 = 3", 310,
            get_font(65), (30, 70, 130)
        )

    elif any(w in lower for w in ["वर्णमाला", "अक्षर", "alphabet", "अ आ", "क ख"]):
        letters = ["अ", "आ", "इ", "ई", "क", "ख"]
        letter = letters[index % len(letters)]

        draw.rounded_rectangle(
            (430, 145, 850, 440),
            radius=40,
            fill=(255, 245, 190),
            outline=(80, 80, 80),
            width=5
        )

        draw_center(
            draw, letter, 155,
            get_font(180), (190, 55, 65)
        )

        draw_center(
            draw, "आओ सीखें!", 355,
            get_font(40), (30, 70, 130)
        )

    elif any(w in lower for w in ["जानवर", "शेर", "हाथी", "बिल्ली", "कुत्ता", "गाय"]):
        draw.ellipse(
            (500, 170, 780, 450),
            fill=(245, 185, 95),
            outline=(90, 55, 30),
            width=6
        )

        draw.polygon(
            [(520, 245), (480, 120), (620, 190)],
            fill=(245, 185, 95)
        )

        draw.polygon(
            [(660, 190), (800, 120), (760, 260)],
            fill=(245, 185, 95)
        )

        draw.ellipse((565, 270, 600, 305), fill="black")
        draw.ellipse((685, 270, 720, 305), fill="black")
        draw.ellipse((610, 325, 675, 365), fill=(220, 90, 90))

    elif any(w in lower for w in ["सौरमंडल", "ग्रह", "सूर्य", "पृथ्वी", "चंद्रमा", "अंतरिक्ष"]):
        draw.ellipse(
            (550, 170, 730, 350),
            fill=(255, 190, 35)
        )

        draw.ellipse(
            (390, 180, 880, 470),
            outline=(100, 100, 140),
            width=4
        )

        draw.ellipse((450, 240, 510, 300), fill=(70, 140, 230))
        draw.ellipse((790, 330, 850, 390), fill=(190, 100, 80))

    elif any(w in lower for w in ["पेड़", "पौधे", "पत्ते", "प्रकृति", "बीज"]):
        draw.rectangle(
            (590, 320, 690, 470),
            fill=(155, 85, 45)
        )

        draw.ellipse((490, 180, 650, 330), fill=(60, 170, 85))
        draw.ellipse((640, 170, 800, 320), fill=(65, 185, 95))
        draw.ellipse((555, 100, 720, 270), fill=(50, 155, 75))

    else:
        draw.rounded_rectangle(
            (420, 155, 860, 440),
            radius=35,
            fill=(255, 245, 190),
            outline=(80, 80, 80),
            width=5
        )

        draw_center(
            draw, "A B C", 195,
            get_font(80), (190, 55, 65)
        )

        draw_center(
            draw, "1 2 3", 305,
            get_font(65), (30, 100, 170)
        )

    # Story text panel
    draw.rounded_rectangle(
        (35, 485, 1245, 680),
        radius=30,
        fill=(255, 255, 255),
        outline=(50, 70, 100),
        width=4
    )

    font = get_font(29)
    lines = textwrap.wrap(text, width=58)[:4]

    y = 505

    for line in lines:
        draw_center(
            draw,
            line,
            y,
            font,
            (25, 35, 55)
        )
        y += 40

    path = folder / f"scene_{index:03d}.jpg"
    img.save(path, quality=94)

    return path


async def make_voice(story, audio):
    communicate = edge_tts.Communicate(
        text=story,
        voice=VOICE,
        rate=VOICE_RATE,
        pitch=VOICE_PITCH
    )

    await communicate.save(str(audio))


def main():

    stories = sorted(
        Path("stories").glob("lesson_*.txt")
    )

    if not stories:
        raise RuntimeError("कहानी की TXT फाइल नहीं मिली")

    story_file = stories[-1]

    story = story_file.read_text(
        encoding="utf-8"
    ).strip()

    if len(story) < 100:
        raise RuntimeError("कहानी बहुत छोटी है")

    # Read matching SEO metadata
    timestamp = story_file.stem.replace("lesson_", "")
    metadata_file = Path("stories") / f"metadata_{timestamp}.json"

    title = "आओ सीखें और खेलें!"

    if metadata_file.exists():
        with metadata_file.open("r", encoding="utf-8") as file:
            metadata = json.load(file)

        title = metadata.get("title", title)

    output_folder = Path("videos")
    output_folder.mkdir(exist_ok=True)

    work = output_folder / "work"
    work.mkdir(exist_ok=True)

    print("कहानी:", story_file.name)
    print("वीडियो टाइटल:", title)

    # Split story into readable scenes
    sentences = re.split(r'(?<=[।!?])\s+', story)

    paragraphs = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        if len(current) + len(sentence) > 180 and current:
            paragraphs.append(current)
            current = sentence
        else:
            current = (current + " " + sentence).strip()

    if current:
        paragraphs.append(current)

    if not paragraphs:
        paragraphs = [story[i:i + 180] for i in range(0, len(story), 180)]

    # Keep the number of scenes manageable
    if len(paragraphs) > 30:
        size = (len(paragraphs) + 29) // 30
        paragraphs = [
            " ".join(paragraphs[i:i + size])
            for i in range(0, len(paragraphs), size)
        ]

    scenes = []

    for i, paragraph in enumerate(paragraphs):
        print("दृश्य बना रहा है:", i + 1, "/", len(paragraphs))

        scenes.append(
            make_scene(paragraph, i, work, title)
        )

    print("हिंदी आवाज़ तैयार हो रही है...")

    audio = work / "voice.mp3"

    asyncio.run(make_voice(story, audio))

    probe = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio)
    ], text=True)

    duration = float(probe.strip())

    scene_duration = duration / len(scenes)

    concat_file = work / "scenes.txt"

    with concat_file.open("w", encoding="utf-8") as file:
        for scene in scenes:
            file.write(f"file '{scene.resolve()}'\n")
            file.write(f"duration {scene_duration:.4f}\n")

        file.write(f"file '{scenes[-1].resolve()}'\n")

    filename = datetime.now().strftime(
        "study_cartoon_%Y%m%d_%H%M%S.mp4"
    )

    video = output_folder / filename

    print("HD वीडियो तैयार हो रहा है...")

    subprocess.run([
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-i", str(audio),
        "-r", "24",
        "-vf", "scale=1280:720,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        str(video)
    ], check=True)

    print("वीडियो तैयार:", video)
    print("वीडियो अवधि:", round(duration / 60, 2), "मिनट")
    print("आवाज़:", VOICE)


if __name__ == "__main__":
    main()
