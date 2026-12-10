# Auto Explainer Video — Flat Cartoon + Vietnamese Narration

Tạo video giải thích hoạt hình phẳng kiểu Facebook One Piece / Đế chế La Mã / Ai Cập / Tam Quốc / Nước Mỹ — chỉ cần nhập **chủ đề**, nhận **video đầy đủ có giọng đọc tiếng Việt**.

## Demo đã làm
- Đế chế La Mã — 50s, 5 cảnh
- Ai Cập cổ đại — 48s, 5 cảnh
- Tam Quốc — 50s, 5 cảnh
- Nước Mỹ hình thành và phát triển — 48s, 5 cảnh

## Cách dùng nhanh (v3 — khuyên dùng)

```bash
pip install -r requirements.txt
python auto_video_v3.py --topic "Tam Quốc" --scenes 5 --lang vi
# -> output/tam-quoc-full.mp4
```

### Chỉ cần topic, auto viết kịch bản
```bash
python auto_video_v3.py --topic "Vikings" --auto-script
```

### Nhập sẵn kịch bản
```bash
python auto_video_v3.py --script scripts/tam-quoc.txt
```

## Cấu trúc
```
auto_video.py       # v1: Edge-TTS + Pollinations + Pillow + MoviePy
auto_video_v2.py    # v2: Gemini image + faster-whisper align
auto_video_v3.py    # v3: Gemini auto-script + MuseTalk/SadTalker lip-sync fallback
requirements.txt
scripts/            # kịch bản mẫu
examples/           # link video demo
```

## Pipeline
1. **Script** — Gemini auto-viết 5 cảnh, mỗi cảnh 1 câu thoại ~8-10s, giọng kể tiếng Việt
2. **Image** — Gemini / Pollinations, style: `Flat cartoon explainer, thick outlines, warm colors, no text`
3. **Voice** — Edge-TTS `vi-VN-NamMinhNeural` (hoặc `vi-VN-HoaiMyNeural`)
4. **Video** — Mỗi ảnh -> video 10s + narration + slow pan/zoom
5. **Concat** — MoviePy ghép 5 cảnh -> video 48-50s, 720p, 24fps

## Prompt chuẩn cho ảnh
```
Flat cartoon explainer style, [chủ đề], [chi tiết cảnh], warm colors, thick outlines, simple cartoon, no text
```

## Prompt chuẩn cho video
```
Animate this flat cartoon explainer image into a video. A Vietnamese male narrator speaks clearly in Vietnamese: '[lời thoại]'. Camera slowly pans, warm colors, flat cartoon explainer style.
```

## Yêu cầu
- Python 3.10+
- `GEMINI_API_KEY` nếu dùng v2/v3 (tạo tại https://aistudio.google.com)
- FFmpeg

## License
MIT
