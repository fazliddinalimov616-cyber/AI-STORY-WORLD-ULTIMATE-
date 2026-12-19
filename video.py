import asyncio, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
from app.subtitles import make_srt

W, H = 1080, 1920

def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(text, max_chars=23):
    return textwrap.wrap(text, width=max_chars)

def create_video(script: dict, lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"story_{lang}")
    png, mp3, srt, mp4 = base+".png", base+".mp3", base+".srt", base+".mp4"
    img = Image.new("RGB", (W,H))
    px = img.load()
    for y in range(H):
        t = y/H
        col = (int(15+35*t), int(25+25*t), int(65+65*t))
        for x in range(W):
            px[x,y] = col
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((65,250,1015,1640), radius=55, outline=(150,190,255), width=5, fill=(20,35,80))
    title = script.get("hook") or script.get("title","AI STORY")
    y=430
    for line in wrap(title, 19):
        box=d.textbbox((0,0),line,font=font(76))
        d.text(((W-(box[2]-box[0]))/2,y),line,font=font(76),fill="white",stroke_width=2,stroke_fill=(0,0,0))
        y += 105
    d.text((110,1330), "AI STORY WORLD", font=font(42), fill=(190,220,255))
    img.save(png)
    narration = script.get("narration","")
    try:
        import edge_tts
        async def tts():
            voice = "uz-UZ-MadinaNeural" if lang=="uz" else "en-US-AriaNeural"
            await edge_tts.Communicate(narration, voice).save(mp3)
        asyncio.run(tts())
    except Exception as e:
        if os.path.exists(mp3):
            os.remove(mp3)
        raise RuntimeError(f"AI ovoz yaratilmadi: {e}. Internet/edge-tts xizmatini tekshiring.")
    make_srt(narration, srt, 35)
    # Simple motion: still image with audio. This is a demo video, not real 3D animation.
    cmd=["ffmpeg","-y","-loop","1","-i",png,"-i",mp3,"-vf","scale=1080:1920,format=yuv420p","-c:v","libx264","-tune","stillimage","-c:a","aac","-b:a","192k","-shortest","-pix_fmt","yuv420p",mp4]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mp4, srt
