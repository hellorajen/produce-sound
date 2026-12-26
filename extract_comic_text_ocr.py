import os
import glob
import csv
import easyocr

def extract_text_and_update_prompts():
    print("🔍 Initializing OCR Engine...")
    reader = easyocr.Reader(['en'], gpu=False)

    image_dir = "flow_assets/images"
    csv_path = "flow_assets/google_flow_manifest.csv"

    if not os.path.exists(image_dir):
        print("❌ Could not find flow_assets/images/ folder!")
        return

    panel_files = sorted(glob.glob(os.path.join(image_dir, "*.png")))
    print(f"📖 Found {len(panel_files)} panel images. Updating prompts with exact dialogue...\n")

    manifest_rows = []
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8") as f:
            manifest_rows = list(csv.DictReader(f))

    for idx, img_path in enumerate(panel_files):
        filename = os.path.basename(img_path)
        
        # 1. OCR text extraction from speech bubbles
        text_lines = reader.readtext(img_path, detail=0)
        exact_dialogue = " ".join(text_lines).strip()
        
        # Fallback if OCR finds blank text
        if not exact_dialogue:
            exact_dialogue = "Dialogue for scene"

        print(f"  💬 Scene {idx+1:02d} [{filename}]: \"{exact_dialogue}\"")

        if idx < len(manifest_rows):
            character = manifest_rows[idx].get("character", "Customer")
            
            # 2. Update Row Data
            manifest_rows[idx]["dialogue_text"] = exact_dialogue
            
            # 3. Format Google Flow Prompt WITH DIALOGUE IN DOUBLE QUOTES
            manifest_rows[idx]["google_flow_prompt"] = (
                f"9:16 high-resolution 2D comic animation. Character: {character}, looking directly at camera, "
                f'speaking: "{exact_dialogue}". '
                f"Cinematic push-in zoom, expressive facial motion, natural eye blinks, mouth lip-syncing to spoken words."
            )

    # Save updated CSV (Close file in Excel before running!)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        writer.writeheader()
        writer.writerows(manifest_rows)

    print(f"\n🎉 SUCCESS! Updated 'google_flow_manifest.csv' with dialogue-infused prompts!")

if __name__ == "__main__":
    extract_text_and_update_prompts()