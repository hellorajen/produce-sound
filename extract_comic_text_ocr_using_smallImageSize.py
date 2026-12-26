import os
import glob
import csv
import gc
from PIL import Image
import easyocr

def extract_text_low_memory():
    print("🔍 Initializing Low-Memory OCR Engine...")
    reader = easyocr.Reader(['en'], gpu=False)

    image_dir = "flow_assets/images"
    csv_path = "flow_assets/google_flow_manifest.csv"

    if not os.path.exists(image_dir):
        print("❌ Could not find flow_assets/images/ folder!")
        return

    panel_files = sorted(glob.glob(os.path.join(image_dir, "*.png")))
    print(f"📖 Found {len(panel_files)} panel images. Processing OCR...\n")

    # Read existing manifest if present to preserve character assignments
    existing_rows = []
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8") as f:
            try:
                existing_rows = list(csv.DictReader(f))
            except Exception:
                existing_rows = []

    updated_rows = []
    VOICE_ROLES = ["Customer", "Bank Grievance Officer", "AI Supervisor Agent"]

    for idx, img_path in enumerate(panel_files):
        filename = os.path.basename(img_path)
        
        # 1. Downscale image to 1000px thumbnail to protect RAM
        img = Image.open(img_path)
        img.thumbnail((1000, 1000))
        temp_thumb = f"temp_ocr_thumb_{idx}.png"
        img.save(temp_thumb)
        
        # 2. Extract text with EasyOCR
        text_lines = reader.readtext(temp_thumb, detail=0)
        exact_dialogue = " ".join(text_lines).strip()
        
        # Clean up temporary thumbnail
        if os.path.exists(temp_thumb):
            os.remove(temp_thumb)
            
        if not exact_dialogue:
            exact_dialogue = f"Dialogue line for scene {idx+1}"

        print(f"  💬 Scene {idx+1:02d} [{filename}]: \"{exact_dialogue}\"")

        # Determine character role
        if idx < len(existing_rows) and existing_rows[idx].get("character"):
            character = existing_rows[idx]["character"]
        else:
            character = VOICE_ROLES[idx % len(VOICE_ROLES)]

        audio_file = f"voice_scene_{idx+1:02d}.wav"

        # 3. Format Google Flow Prompt WITH EXACT DIALOGUE IN DOUBLE QUOTES
        flow_prompt = (
            f"9:16 high-resolution 2D comic animation. Character: {character}, looking directly at camera, "
            f'speaking: "{exact_dialogue}". '
            f"Cinematic push-in zoom, expressive facial motion, natural eye blinks, mouth lip-syncing to spoken words."
        )

        updated_rows.append({
            "scene_number": idx + 1,
            "character": character,
            "dialogue_text": exact_dialogue,
            "image_file": filename,
            "audio_file": audio_file,
            "google_flow_prompt": flow_prompt
        })

        gc.collect()

    # Save updated CSV safely
    if updated_rows:
        os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(updated_rows[0].keys()))
            writer.writeheader()
            writer.writerows(updated_rows)
        print(f"\n🎉 SUCCESS! Generated '{csv_path}' with exact dialogue prompts!")
    else:
        print("⚠️ No panel images were found to process.")

if __name__ == "__main__":
    extract_text_low_memory()