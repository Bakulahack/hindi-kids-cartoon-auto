
import subprocess
import textwrap
from pathlib import Path
from datetime import datetime
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
SPEECH_SPEED = 1.15

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def make_scene(text, index, folder):
    colors = [
        (120, 190, 235),
        (150, 210, 170),
        (245, 190, 120),
        (190, 165, 225)
    ]

    bg = colors[index % len(colors)]
    img = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)

    # Cartoon landscape
    draw.ellipse((950, 65, 1100, 215), fill=(255, 220, 80))
    draw.ellipse((-100, 430, 650, 950), fill=(75, 165, 100))
    draw.ellipse((500, 450, 1350, 950), fill=(55, 145, 90))

    # Cartoon character
    x = 640
    y = 320

    draw.ellipse(
        (x-90, y-100, x+90, y+80),
        fill=(255, 220, 175),
        outline=(70, 50, 40),
        width=6
    )

    draw.ellipse((x-45, y-35, x-25, y-15), fill=(20, 20, 20))
    draw.ellipse((x+25, y-35, x+45, y-15), fill=(20, 20, 20))

    draw.arc(
        (x-35, y+5, x+35, y+55),
        0, 180,
        fill=(120, 40, 40),
        width=6
    )

    draw.ellipse(
        (x-105, y-125, x+105, y-65),
        fill=(80, 55, 35)
    )

    # Story text panel
    draw.rounded_rectangle(
        (65, 500, 1215, 675),
        radius=28,
        fill=(255, 255, 255),
        outline=(50, 50, 50),
        width=3
    )

    font = get_font(31)
    lines = textwrap.wrap(text, width=65)[:4]

    yy = 525

    for line in lines:
        draw.text(
            (100, yy),
            line,
            font=font,
            fill=(25, 25, 25)
        )
        yy += 42

    path = folder / f"scene_{index:03d}.jpg"
    img.save(path, quality=90)

    return path


def main():
    stories = sorted(Path("stories").glob("*.txt"))

    if not stories:
        raise RuntimeError("stories folder में कोई कहानी नहीं मिली")

    story_file = stories[-1]
    story = story_file.read_text(encoding="utf-8").strip()

    if len(story) < 100:
        raise RuntimeError("कहानी बहुत छोटी है")

    output_folder = Path("videos")
    output_folder.mkdir(exist_ok=True)

    work = output_folder / "work"
    work.mkdir(exist_ok=True)

    print("कहानी पढ़ी:", story_file.name)
    print("हिंदी आवाज़ बनाई जा रही है...")

    audio = work / "voice.mp3"

    gTTS(
        text=story,
        lang="hi",
        slow=False
    ).save(str(audio))

    paragraphs = [
        p.strip()
        for p in story.splitlines()
        if len(p.strip()) > 25
    ]

    if not paragraphs:
        paragraphs = [
            story[i:i+250]
            for i in range(0, len(story), 250)
        ]

    scenes = []

    for i, paragraph in enumerate(paragraphs):
        scenes.append(make_scene(paragraph, i, work))

    probe = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio)
    ], text=True)

    duration = float(probe.strip())

    # तेज आवाज़ के अनुसार वीडियो की अवधि
    scene_duration = duration / SPEECH_SPEED / len(scenes)

    concat_file = work / "scenes.txt"

    with concat_file.open("w", encoding="utf-8") as f:
        for scene in scenes:
            f.write(f"file '{scene.resolve()}'\n")
            f.write(f"duration {scene_duration:.4f}\n")

        f.write(f"file '{scenes[-1].resolve()}'\n")

    filename = datetime.now().strftime(
        "cartoon_%Y%m%d_%H%M%S.mp4"
    )

    video = output_folder / filename

    print("वीडियो तैयार हो रहा है...")
    print("आवाज की गति:", SPEECH_SPEED)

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
        "-filter:a", "atempo=1.15",
        "-shortest",
        str(video)
    ], check=True)

    print("वीडियो सफलतापूर्वक बना:", video)


if __name__ == "__main__":
    main()
