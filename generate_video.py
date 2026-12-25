import asyncio
import json
import os
import numpy as np
from PIL import Image, ImageDraw
import edge_tts
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

# --- 1. CONFIGURATION ---
ARCHETYPE_VOICES = {
    "ramu":  "en-IN-PrabhatNeural",  # Customer (higher pitch)
    "sanju": "hi-IN-MadhurNeural",   # Bank Rep
    "madhu": "en-IN-NeerjaNeural"    # Central Regulator / Manager
}

FEELING_PRESETS = {
    "innocent_earnest":    {"rate": "+0%",   "pitch": "+15Hz"},
    "innocent_confused":   {"rate": "-5%",   "pitch": "+20Hz"},
    "slick_dodging":       {"rate": "+15%",  "pitch": "+0Hz"},
    "slick_overconfident": {"rate": "+20%",  "pitch": "+5Hz"},
    "commanding_leader":   {"rate": "+5%",   "pitch": "+0Hz"},
    "default":             {"rate": "+0%",   "pitch": "+0Hz"}
}

# Image mapping for your 3 characters
IMAGE_MAP = {
    "ramu":  ["stressed_customer_portrait.png", "ramu.png", "customer.png"],
    "sanju": ["opera_bank_teller_portrait.png", "sanju.png", "banker.png"],
    "madhu": ["manager_madhu_portrait.png", "madhu.png", "manager.png"]
}

BADGE_COLORS = {
    "ramu":  (240, 160, 20),   # Amber
    "sanju": (40, 140, 220),   # Electric Blue
    "madhu": (220, 40, 40)     # Crimson Red
}

def find_image(archetype):
    for filename in IMAGE_MAP.get(archetype, []):
        if os.path.exists(filename):
            return filename
    pngs = [f for f in os.listdir(".") if f.endswith(".png")]
    return pngs[0] if pngs else None

def set_clip_duration(clip, d):
    return clip.with_duration(d) if hasattr(clip, "with_duration") else clip.set_duration(d)

def set_clip_audio(clip, a):
    return clip.with_audio(a) if hasattr(clip, "with_audio") else clip.set_audio(a)


# --- 2. AUDIO GENERATION ---
async def generate_line_audio(text, voice, rate, pitch, output_file):
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(output_file)


# --- 3. AUTOMATED VIDEO BUILDER ---
def build_short_video():
    if not os.path.exists("script.json"):
        print("❌ Error: script.json not found!")
        return

    with open("script.json", "r", encoding="utf-8") as f:
        script_data = json.load(f)

    print(f"🎬 Starting Automated Video Builder for {len(script_data)} dialogue lines...\n")
    os.makedirs("temp_audio", exist_ok=True)
    video_clips = []
    
    W_OUT, H_OUT = 1080, 1920  # 9:16 Vertical Short

    for line in script_data:
        line_id = line.get("id")
        archetype = line.get("archetype", "ramu").lower()
        character_name = line.get("character_name", "Character")
        feeling = line.get("feeling", "default")
        text = line.get("text", "")

        voice = ARCHETYPE_VOICES.get(archetype, "en-IN-PrabhatNeural")
        modulation = FEELING_PRESETS.get(feeling, FEELING_PRESETS["default"])
        audio_path = f"temp_audio/line_{line_id}.mp3"

        print(f"🎙️ Line {line_id}: Generating audio [{character_name}]...")
        asyncio.run(generate_line_audio(text, voice, modulation["rate"], modulation["pitch"], audio_path))

        img_path = find_image(archetype)
        if not img_path:
            print(f"❌ Error: No image found for {archetype}.")
            return

        audio_clip = AudioFileClip(audio_path)
        duration = audio_clip.duration

        # --- Base Frame Generation (Pillow) ---
        pil_base = Image.open(img_path).convert("RGB")
        im_w, im_h = pil_base.size
        scale = max(W_OUT / im_w, H_OUT / im_h)
        nw, nh = int(im_w * scale), int(im_h * scale)
        pil_base = pil_base.resize((nw, nh), Image.Resampling.LANCZOS)
        
        # Center Crop to 9:16
        l_crop = (nw - W_OUT) // 2
        t_crop = (nh - H_OUT) // 2
        pil_base = pil_base.crop((l_crop, t_crop, l_crop + W_OUT, t_crop + H_OUT))

        draw = ImageDraw.Draw(pil_base)

        # Character Header Badge
        badge_rgb = BADGE_COLORS.get(archetype, (100, 100, 100))
        draw.rectangle([60, 120, W_OUT - 60, 240], fill=badge_rgb)
        draw.text((100, 165), f"🎙️  {character_name.upper()}", fill=(255, 255, 255))

        # Subtitle Box
        draw.rectangle([50, H_OUT - 480, W_OUT - 50, H_OUT - 140], fill=(0, 0, 0))

        # Caption Word Wrap
        words = text.split()
        wrapped_lines, curr = [], []
        for w in words:
            curr.append(w)
            if len(" ".join(curr)) > 26:
                wrapped_lines.append(" ".join(curr[:-1]))
                curr = [w]
        if curr:
            wrapped_lines.append(" ".join(curr))

        y_text = H_OUT - 450
        for line_txt in wrapped_lines[:4]:
            draw.text((80, y_text), line_txt, fill=(255, 255, 0))
            y_text += 70

        # --- Motion & Camera Effects ---
        img_np = np.array(pil_base)
        base_clip = set_clip_duration(ImageClip(img_np), duration)
        is_angry = feeling == "commanding_leader"

        def apply_camera_motion(get_frame, t):
            frame = get_frame(t)
            h, w, _ = frame.shape
            
            # Ken Burns slow zoom (1.0 to 1.12)
            z = 1.0 + 0.12 * (t / max(duration, 0.1))
            
            # Camera shake when Madhu enforces the SRT deadline
            shk_x = int(np.random.uniform(-14, 14)) if (is_angry and (t < 0.3 or (duration - t) < 0.3)) else 0
            shk_y = int(np.random.uniform(-14, 14)) if (is_angry and (t < 0.3 or (duration - t) < 0.3)) else 0

            pf = Image.fromarray(frame)
            nw_z, nh_z = int(w * z), int(h * z)
            pf = pf.resize((nw_z, nh_z), Image.Resampling.BILINEAR)

            lc = max(0, min(nw_z - w, (nw_z - w) // 2 + shk_x))
            tc = max(0, min(nh_z - h, (nh_z - h) // 2 + shk_y))

            return np.array(pf.crop((lc, tc, lc + w, tc + h)))

        anim_clip = base_clip.transform(apply_camera_motion)
        anim_clip = set_clip_audio(anim_clip, audio_clip)
        video_clips.append(anim_clip)

    # Stitch all clips together into final video
    print("\n🎥 Rendering final video file...")
    final_video = concatenate_videoclips(video_clips, method="compose")
    output_filename = "final_short_video.mp4"
    final_video.write_videofile(output_filename, fps=24, codec="libx264", audio_codec="aac")

    print(f"\n🎉 SUCCESS! Generated ready-to-post Short: {output_filename}")

if __name__ == "__main__":
    build_short_video()