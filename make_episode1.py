from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import subprocess
import shutil

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
OUT = ROOT / "episode_01_im_done"
OUT.mkdir(exist_ok=True)
W, H = 720, 1280

def font(size, bold=False):
    paths = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
             r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    for p in paths:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

slides = [
    ("LivingRoom.webp", "MAMA SAID SHE GOT IT", "EPISODE 1  •  I'M DONE"),
    ("Marcus.webp", "“I'm done, Tanya. I'm done with this marriage.”", "One sentence changed everything."),
    ("TanyaScrubs.webp", "“I pay the rent. I buy the groceries. I take care of these kids.”", "Tanya had carried the house on her back."),
    ("TanyaWalmartVest.webp", "“And who keeps this roof over their heads if I stop working?”", "Neither of them was ready to back down."),
    ("KidsRoom.webp", "Behind the bedroom door, three children listened.", "They knew this fight. They knew when to stay quiet."),
    ("Marcus.webp", "“One day you'll prove your point and lose everything you were proving it for.”", "Then Marcus walked out."),
    ("LivingRoom.webp", "The door slammed. Tanya stood tall for five seconds.", "Then the strength left her."),
    ("TanyaScrubs.webp", "She slid down the wall and cried where the neighbors couldn't hear.", "She thought no one had seen her break."),
    ("TwinsTogether.webp", "The bedroom door opened slowly.", "Three little feet stepped into the hallway…"),
    ("Micah.webp", "What would the children say to their mother?", "EPISODE 2  •  FOR YOUR GOOD  —  NEXT"),
]

def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width: line = trial
        else: lines.append(line); line = word
    if line: lines.append(line)
    return lines

for i, (img_name, caption, sub) in enumerate(slides):
    src = Image.open(ASSETS / img_name).convert("RGB")
    bg = ImageEnhance.Brightness(ImageOps.fit(src, (W, H), method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(22))).enhance(.42)
    # Keep portrait artwork crisp and legible over a softly filled vertical canvas.
    art = src.copy(); art.thumbnail((W - 54, 900), Image.Resampling.LANCZOS)
    x, y = (W-art.width)//2, 75
    bg.paste(art, (x, y))
    shade = Image.new("RGBA", (W, H), (0,0,0,0)); sd = ImageDraw.Draw(shade)
    sd.rectangle((0, 0, W, 64), fill=(8, 10, 16, 190))
    sd.rectangle((0, 930, W, H), fill=(8, 10, 16, 235))
    bg = Image.alpha_composite(bg.convert("RGBA"), shade)
    d = ImageDraw.Draw(bg)
    d.text((28, 20), "MAMA SAID SHE GOT IT", font=font(23, True), fill=(255,255,255,245))
    d.text((W-28, 23), f"{i+1:02d}/{len(slides):02d}", font=font(19, True), fill=(240,200,120,255), anchor="ra")
    f = font(35, True)
    lines = wrap(d, caption, f, W-76)
    total = len(lines)*46 + 26
    yy = 952 + max(0, (174-total)//2)
    for line in lines:
        d.text((W//2, yy), line, font=f, fill="white", anchor="ma", stroke_width=1, stroke_fill=(0,0,0,140)); yy += 46
    sf = font(23)
    for line in wrap(d, sub, sf, W-70):
        d.text((W//2, 1170), line, font=sf, fill=(238,205,150,255), anchor="mm")
    bg.convert("RGB").save(OUT / f"frame_{i+1:03}.png", quality=95)

# A matching subtitle file makes the captions easy to reuse or edit in an editor.
def stamp(seconds): return f"00:00:{seconds:02d},000"
with (OUT / "captions.srt").open("w", encoding="utf-8") as f:
    for i, (_, caption, sub) in enumerate(slides):
        start, end = i*4, (i+1)*4
        f.write(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{caption}\n{sub}\n\n")

# Assemble stills into a silent H.264 vertical MP4. Use the ffmpeg already
# installed by the sibling Drama project's Python environment when available.
ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    candidate = Path(r"C:\Users\ASUS\Drama\.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe")
    if candidate.exists(): ffmpeg = str(candidate)
if not ffmpeg:
    raise RuntimeError("Install ffmpeg or set FFMPEG_EXE to render the MP4.")
mp4 = OUT / "episode_01_im_done.mp4"
cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "1/4", "-i",
       str(OUT / "frame_%03d.png"), "-c:v", "libx264", "-preset", "fast", "-crf", "20",
       "-pix_fmt", "yuv420p", "-r", "24", "-movflags", "+faststart", str(mp4)]
subprocess.run(cmd, timeout=180, check=True)
if mp4.stat().st_size < 100_000:
    raise RuntimeError(f"MP4 render looks incomplete: {mp4.stat().st_size} bytes")
print(f"Created {mp4} ({mp4.stat().st_size:,} bytes)")
