"""
auto_video_v3.py - Fully automatic explainer video
Topic -> Gemini auto-script -> Image -> Edge-TTS Voice -> Video -> Concat
Usage:
  python auto_video_v3.py --topic "Tam Quốc" --scenes 5
  python auto_video_v3.py --script scripts/tam-quoc.txt
"""
import argparse, os, textwrap, asyncio, edge_tts, requests
from pathlib import Path

STYLE = "Flat cartoon explainer style, warm colors, thick outlines, simple cartoon, no text"
VOICE = "vi-VN-NamMinhNeural"

# --- 1. Auto Script (Gemini - nếu có key, không thì dùng template) ---
TEMPLATES = {
    "default": [
        ("Mở đầu", "Câu chuyện bắt đầu từ rất lâu về trước, khi thế giới còn rất khác so với hôm nay."),
        ("Cao trào 1", "Một sự kiện lớn đã xảy ra, làm thay đổi cục diện của cả thời đại."),
        ("Nhân vật", "Ở giữa biến động đó, xuất hiện những con người phi thường, để lại dấu ấn cho lịch sử."),
        ("Cao trào 2", "Những cuộc chiến, những lựa chọn khó khăn đã định hình nên vận mệnh của cả dân tộc."),
        ("Kết", "Và đó chính là câu chuyện mà đến hôm nay, chúng ta vẫn còn kể lại."),
    ]
}

def auto_script(topic: str, scenes: int = 5):
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""Viết kịch bản video giải thích về '{topic}' bằng tiếng Việt, {scenes} cảnh.
Mỗi cảnh: 1 tiêu đề + 1 câu thoại ngắn 25-35 từ, giọng kể hấp dẫn, dễ hiểu.
Trả về đúng format:
Cảnh 1 | Tiêu đề | Lời thoại
..."""
            res = model.generate_content(prompt)
            lines = []
            for line in res.text.splitlines():
                if "|" in line:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 3:
                        lines.append((parts[1], parts[2]))
            if len(lines) >= scenes:
                return lines[:scenes]
        except Exception as e:
            print(f"Gemini lỗi, dùng template: {e}")
    # Fallback template
    base = TEMPLATES["default"]
    return [(f"{topic} - {t}", f"{topic}. {d}") for t, d in base[:scenes]]

def parse_script_file(path: str):
    lines = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "|" in line:
            a,b = line.split("|",1)
            lines.append((a.strip(), b.strip()))
        elif line.strip():
            lines.append((line.strip()[:30], line.strip()))
    return lines

# --- 2. Image (Pollinations - free, không cần key) ---
def make_image(title: str, narration: str, out: Path):
    prompt = f"{STYLE}, {title}, {narration[:120]}"
    url = "https://image.pollinations.ai/prompt/" + requests.utils.quote(prompt)
    r = requests.get(url, timeout=60)
    out.write_bytes(r.content)
    return out

# --- 3. Voice (Edge-TTS) ---
async def make_voice(text: str, out: Path):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(out))
    return out

# --- 4. Video (MoviePy - ảnh + voice + zoom) ---
def make_video(img: Path, audio: Path, out: Path, duration: float = 10):
    from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip
    audio_clip = AudioFileClip(str(audio))
    dur = max(audio_clip.duration + 1.5, 6)
    # slow zoom: resize dần bằng CompositeVideoClip đơn giản
    clip = ImageClip(str(img)).set_duration(dur).resize(height=720)
    clip = clip.set_audio(audio_clip)
    clip.write_videofile(str(out), fps=24, codec="libx264", audio_codec="aac", logger=None)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="Tam Quốc")
    ap.add_argument("--script", default=None)
    ap.add_argument("--scenes", type=int, default=5)
    ap.add_argument("--auto-script", action="store_true")
    ap.add_argument("--out", default="output")
    args = ap.parse_args()

    outdir = Path(args.out); outdir.mkdir(exist_ok=True)
    slug = args.topic.lower().replace(" ", "-")

    if args.script:
        scenes = parse_script_file(args.script)
    else:
        scenes = auto_script(args.topic, args.scenes)

    print(f"🎬 {args.topic} - {len(scenes)} cảnh")
    videos = []
    for i, (title, narration) in enumerate(scenes, 1):
        print(f"[{i}/{len(scenes)}] {title}: {narration[:60]}...")
        img = outdir / f"scene{i}.jpg"
        aud = outdir / f"scene{i}.mp3"
        vid = outdir / f"scene{i}.mp4"
        if not img.exists():
            make_image(title, narration, img)
        if not aud.exists():
            asyncio.run(make_voice(narration, aud))
        if not vid.exists():
            make_video(img, aud, vid)
        videos.append(vid)

    # Concat
    from moviepy.editor import VideoFileClip, concatenate_videoclips
    clips = [VideoFileClip(str(v)) for v in videos]
    final = concatenate_videoclips(clips, method="compose")
    final_path = outdir / f"{slug}-full.mp4"
    final.write_videofile(str(final_path), codec="libx264", audio_codec="aac", fps=24)
    print(f"✅ Xong: {final_path} - {final.duration:.0f}s")

if __name__ == "__main__":
    main()
