import os
import csv
from moviepy import AudioFileClip

def convert_mp3_to_wav():
    audio_dir = "flow_assets/audio"
    csv_input = "flow_assets/google_flow_manifest.csv"
    
    if not os.path.exists(audio_dir):
        print("❌ Could not find flow_assets/audio directory!")
        return

    mp3_files = [f for f in os.listdir(audio_dir) if f.endswith(".mp3")]
    print(f"🔄 Converting {len(mp3_files)} MP3 files to .wav format...")

    for f in mp3_files:
        mp3_path = os.path.join(audio_dir, f)
        wav_name = f.replace(".mp3", ".wav")
        wav_path = os.path.join(audio_dir, wav_name)
        
        # Convert MP3 to WAV using MoviePy
        clip = AudioFileClip(mp3_path)
        clip.write_audiofile(wav_path, logger=None)
        clip.close()
        print(f"  🎵 Converted: {wav_name}")

    # Update CSV manifest to reference .wav files
    if os.path.exists(csv_input):
        rows = []
        with open(csv_input, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if rows:
            for row in rows:
                if "audio_file" in row:
                    row["audio_file"] = row["audio_file"].replace(".mp3", ".wav")

            # Make sure Excel is closed before running!
            with open(csv_input, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
                
            print("\n📊 Updated google_flow_manifest.csv with .wav filenames!")

    print("\n🎉 All audio files converted to .wav! Ready for Google Flow upload.")

if __name__ == "__main__":
    convert_mp3_to_wav()