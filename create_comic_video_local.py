import os
import glob
import subprocess
from PIL import Image
from moviepy import ImageClip, AudioFileClip
import imageio_ffmpeg

def build_comic_video_ffmpeg_concat():
    img_dir = "flow_assets/images"
    aud_dir = "flow_assets/audio"
    temp_dir = "temp_scene_clips"
    out_file = "final_comic_short.mp4"

    os.makedirs(temp_dir, exist_ok=True)
    panel_files = sorted(glob.glob(os.path.join(img_dir, "*.png")))
    print(f"🎬 Found {len(panel_files)} panel images. Building video...\n")

    rendered_mp4_paths = []

    for idx, img_path in enumerate(panel_files, start=1):
        scene_num = f"{idx:02d}"
        wav_path = os.path.join(aud_dir, f"voice_scene_{scene_num}.wav")
        temp_mp4_path = os.path.join(temp_dir, f"scene_{scene_num}.mp4")

        # Skip rendering if already rendered in previous run!
        if os.path.exists(temp_mp4_path):
            print(f"  ⚡ Found existing Scene {scene_num}.mp4, skipping render.")
            rendered_mp4_paths.append(temp_mp4_path)
            continue

        if os.path.exists(wav_path):
            audio = AudioFileClip(wav_path)
            duration = audio.duration

            # 1. Resize high-res PNG into standard 9:16 canvas (1080x1920)
            pil_img = Image.open(img_path).convert("RGB")
            canvas = Image.new("RGB", (1080, 1920), (15, 15, 20))
            pil_img.thumbnail((1080, 1920), Image.Resampling.LANCZOS)
            offset = ((1080 - pil_img.width) // 2, (1920 - pil_img.height) // 2)
            canvas.paste(pil_img, offset)

            temp_img_path = os.path.join(temp_dir, f"temp_frame_{scene_num}.png")
            canvas.save(temp_img_path)

            # 2. Render single scene MP4 directly to disk
            img_clip = ImageClip(temp_img_path).with_duration(duration)
            final_scene = img_clip.with_audio(audio)

            final_scene.write_videofile(
                temp_mp4_path,
                fps=24,
                codec="libx264",
                audio_codec="aac",
                logger=None
            )

            img_clip.close()
            audio.close()
            final_scene.close()
            if os.path.exists(temp_img_path):
                os.remove(temp_img_path)

            rendered_mp4_paths.append(temp_mp4_path)
            print(f"  ✅ Rendered Scene {scene_num} ({duration:.1f}s)")
        else:
            print(f"  ⚠️ Audio missing for Scene {scene_num}")

    # 3. Fast & Memory-Free FFmpeg Concat Demuxer
    if rendered_mp4_paths:
        print("\n⚙️ Stitching all pre-rendered scenes instantly using FFmpeg...")
        concat_txt_path = os.path.join(temp_dir, "concat_list.txt")
        
        with open(concat_txt_path, "w", encoding="utf-8") as f:
            for p in rendered_mp4_paths:
                abs_p = os.path.abspath(p).replace("\\", "/")
                f.write(f"file '{abs_p}'\n")

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        
        # FFmpeg stream-copy command (instant & zero RAM usage)
        cmd = [
            ffmpeg_exe, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_txt_path,
            "-c", "copy",
            out_file
        ]

        subprocess.run(cmd, check=True)
        print(f"\n🎉 SUCCESS! Generated final complete video short: {out_file}")

if __name__ == "__main__":
    build_comic_video_ffmpeg_concat()