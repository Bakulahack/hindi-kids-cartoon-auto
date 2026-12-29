
import subprocess
import textwrap
import asyncio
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


def draw_visual(draw, text, index):
    lower = text.lower()

    # Maths
    if any(word in lower for word in [
        "गिनती", "जोड़", "घटाव", "संख्या", "गणित"
    ]):
        draw.rounded_rectangle(
            (390, 170, 890, 420),
            radius=35,
            fill=(255, 245, 190),
            outline=(80, 80, 80),
            width=5
        )

        for i in range(5):
            x = 465 + i * 85
            draw.ellipse(
                (x, 235, x + 55, 290),
                fill=(240, 80 + i * 15, 70),
                outline=(100, 50, 30),
                width=3
            )

        draw_center(
            draw, "1 + 2 = 3", 325,
            get_font(48), (30, 70, 130)
        )

    # Hindi and English alphabet
    elif any(word in lower for word in [
        "वर्णमाला", "अक्षर", "alphabet", "अ आ", "क ख"
    ]):
        letters = ["अ", "आ", "इ", "ई", "क", "ख"]
        letter = letters[index % len(letters)]

        draw.rounded_rectangle(
            (420, 140, 860, 440),
            radius=45,
            fill=(255, 245, 190),
            outline=(80, 80, 80),
            width=5
        )

        draw_center(
            draw, letter, 175,
            get_font(190), (190, 55, 65)
        )

        draw_center(
            draw, "आओ सीखें!", 365,
            get_font(38), (30, 70, 130)
        )

    # Animals
    elif any(word in lower for word in [
        "जानवर", "शेर", "हाथी", "बिल्ली", "कुत्ता", "गाय"
    ]):
        draw.ellipse(
            (500, 180, 780, 440),
            fill=(245, 185, 95),
            outline=(90, 55, 30),
            width=6
        )

        draw.polygon(
            [(520, 245), (480, 120), (620, 190)],
            fill=(245, 185, 95),
            outline=(90, 55, 30)
        )

        draw.polygon(
            [(660, 190), (800, 120), (760, 260)],
            fill=(245, 185, 95),
            outline=(90, 55, 30)
        )

        draw.ellipse((565, 270, 600, 305), fill="black")
        draw.ellipse((685, 270, 720, 305), fill="black")
        draw.ellipse((610, 325, 675, 365), fill=(220, 90, 90))

    # Solar system
    elif any(word in lower for word in [
        "सौरमंडल", "ग्रह", "सूर्य", "पृथ्वी", "चंद्रमा", "अंतरिक्ष"
    ]):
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
        draw.ellipse((600, 70, 650, 120), fill=(170, 120, 210))

    # Plants
    elif any(word in lower for word in [
        "पेड़", "पौधे", "पत्ते", "प्रकृति", "बीज"
    ]):
        draw.rectangle(
            (590, 340, 690, 455),
            fill=(155, 85, 45)
        )

        draw.rectangle(
            (630, 210, 650, 370),
            fill=(70, 130, 65)
        )

        draw.ellipse((490, 180, 650, 320), fill=(60, 170, 85))
        draw.ellipse((640, 170, 800, 310), fill=(65, 185, 95))
        draw.ellipse((555, 100, 720, 260), fill=(50, 155, 75))

    # Body and health
    elif any(word in lower for word in [
        "शरीर", "आंख", "आँख", "हाथ", "पैर", "स्वच्छता"
    ]):
        draw.ellipse(
            (565, 130, 715, 280),
            fill=(245, 195, 155)
        )

        draw.rounded_rectangle(
            (555, 280, 725, 460),
            radius=45,
            fill=(80, 145, 220)
        )

        draw.line(
            (555, 320, 420, 430),
            fill=(245, 195, 155),
            width=35
        )

        draw.line(
            (725, 320, 860, 430),
            fill=(245, 195, 155),
            width=35
        )

    # General learning
    else:
        draw.rounded_rectangle(
            (420, 160, 860, 440),
            radius=35,
            fill=(255, 245, 190),
            outline=(80, 80, 80),
            width=5
        )

        draw_center(
            draw, "A B C", 205,
            get_font(80), (190, 55, 65)
        )

        draw_center(
            draw, "1 2 3", 315,
            get_font(65), (30, 100, 170)
        )


def make_scene(text, index, folder):
    colors = [
        (175, 220, 250),
        (180, 235, 190),
        (255, 215, 155),
        (220, 195, 245)
    ]

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        colors[index % 4]
    )

    draw = ImageDraw.Draw(img)

    # Sun and ground
    draw.ellipse(
        (1040, 45, 1160, 165),
        fill=(255, 215, 65)
    )

    draw.ellipse(
        (-100, 540, 650, 900),
        fill=(85, 175, 105)
    )

    draw.ellipse(
        (650, 540, 1400, 900),
        fill=(65, 155, 85)
    )

    # Heading
    draw.rounded_rectangle(
        (40, 25, 1240, 105),
        radius=25,
        fill=(255, 255, 255)
    )

    draw_center(
        draw,
        "आओ सीखें और खेलें!",
        35,
        get_font(42),
        (35, 75, 145)
    )

    # Educational illustration
    draw_visual(draw, text, index)

    # Text panel
    draw.rounded_rectangle(
        (45, 485, 1235, 680),
        radius=30,
        fill=(255, 255, 255),
        outline=(50, 70, 100),
        width=4
    )

    font = get_font(30)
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
    img.save(path, quality=92)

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
    stories = sorted(Path("stories").glob("*.txt"))

    if not stories:
        raise RuntimeError(
            "stories folder में कोई कहानी नहीं मिली"
        )

    story_file = stories[-1]
    story = story_file.read_text(
        encoding="utf-8"
    ).strip()

    if len(story) < 100:
        raise RuntimeError("कहानी बहुत छोटी है")

    output_folder = Path("videos")
    output_folder.mkdir(exist_ok=True)

    work = output_folder / "work"
    work.mkdir(exist_ok=True)

    print("पढ़ाई की स्क्रिप्ट:", story_file.name)

    paragraphs = [
        p.strip()
        for p in story.splitlines()
        if len(p.strip()) > 25
    ]

    if not paragraphs:
        paragraphs = [
            story[i:i + 250]
            for i in range(0, len(story), 250)
        ]

    if len(paragraphs) > 25:
        size = (len(paragraphs) + 24) // 25

        paragraphs = [
            " ".join(paragraphs[i:i + size])
            for i in range(0, len(paragraphs), size)
        ]

    scenes = []

    for i, paragraph in enumerate(paragraphs):
        print("शैक्षिक दृश्य बना रहा है:", i + 1)
        scenes.append(
            make_scene(paragraph, i, work)
        )

    print("प्राकृतिक हिंदी महिला आवाज़ बनाई जा रही है...")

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

    with concat_file.open("w", encoding="utf-8") as f:
        for scene in scenes:
            f.write(f"file '{scene.resolve()}'\n")
            f.write(f"duration {scene_duration:.4f}\n")

        f.write(f"file '{scenes[-1].resolve()}'\n")

    filename = datetime.now().strftime(
        "study_cartoon_%Y%m%d_%H%M%S.mp4"
    )

    video = output_folder / filename

    print("वीडियो तैयार हो रहा है...")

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

    print("वीडियो सफलतापूर्वक बना:", video)
    print("आवाज:", VOICE)


if __name__ == "__main__":
    main()
