# filename: prepare_google_flow_assets.py
# purpose: Prepares comic panels and generates a Google Flow manifest for automated video generation.

import os
import glob
import json
import csv
from PIL import Image
import pypdfium2 as pdfium
from gtts import gTTS

# --- 1. AUTO-DETECT PDF ---
def get_comic_pdf():
    pdf_files = glob.glob("*.pdf")
    if not pdf_files:
        raise FileNotFoundError("❌ No .pdf file found in the project folder! Drop your comic PDF here.")
    print(f"📄 Found Comic PDF: {pdf_files}")
    return pdf_files[0]

# --- 2. CONVERT PDF PAGES TO IMAGES ---
def pdf_to_images(pdf_path, output_dir="comic_pages"):
    os.makedirs(output_dir, exist_ok=True)
    print("⚙️ Converting PDF pages into 300 DPI images with pypdfium2...")
    
    pdf = pdfium.PdfDocument(pdf_path)
    image_paths = []
    
    for i, page in enumerate(pdf):
        image = page.render(scale=300/72).to_pil()
        out_path = os.path.join(output_dir, f"page_{i+1:02d}.png")
        image.save(out_path)
        image_paths.append(out_path)
        print(f"  🖼️ Rendered Page {i+1}: {out_path}")
        
    return image_paths

# --- 3. CROP INDIVIDUAL COMIC PANELS ---
def crop_panels(page_images, output_dir="flow_assets/images", rows=2, cols=2):
    os.makedirs(output_dir, exist_ok=True)
    panel_paths = []
    
    for page_idx, img_path in enumerate(page_images, start=1):
        img = Image.open(img_path).convert("RGB")
        w, h = img.size
        row_h = h // rows
        col_w = w // cols
        
        panel_count = 1
        for r in range(rows):
            for c in range(cols):
                box = (c * col_w, r * row_h, (c + 1) * col_w, (r + 1) * row_h)
                cropped = img.crop(box)
                
                # Trim 2% padding
                pad_w, pad_h = int(col_w * 0.02), int(row_h * 0.02)
                cropped_clean = cropped.crop((pad_w, pad_h, col_w - pad_w, row_h - pad_h))
                
                filename = f"panel_p{page_idx}_{panel_count:02d}.png"
                out_path = os.path.join(output_dir, filename)
                cropped_clean.save(out_path, "PNG")
                panel_paths.append(out_path)
                print(f"  ✂️ Cropped panel: {filename}")
                panel_count += 1
                
    return panel_paths

# --- 4. RELIABLE GOOGLE TTS GENERATOR ---
def generate_voice_gtts(text, output_path, tld="com"):
    """Generates audio using Google TTS (HTTP based, no WebSockets)."""
    # Use different accent TLDs for distinct voice flavors:
    # 'co.in' (Indian English), 'co.uk' (British English), 'com' (US English)
    tts = gTTS(text=text, lang="en", tld=tld, slow=False)
    tts.save(output_path)
    print(f"  🔊 Generated gTTS audio: {output_path}")

# --- 5. MAIN PIPELINE ---
def main():
    pdf_file = get_comic_pdf()
    page_imgs = pdf_to_images(pdf_file)
    cropped_panels = crop_panels(page_imgs)
    
    os.makedirs("flow_assets/audio", exist_ok=True)
    manifest = []
    
    # Accent/TLD mapping for the 3 roles
    ROLE_ACCENTS = {
        "Customer":               "co.in",  # Indian Accent
        "Bank Grievance Officer": "co.uk",  # British Accent
        "AI Supervisor Agent":   "com"     # Standard Accent
    }

    print("\n🎙️ Generating Scene Audio & Google Flow Manifest...")
    
    for idx, panel_path in enumerate(cropped_panels, start=1):
        image_name = os.path.basename(panel_path)
        audio_name = f"voice_scene_{idx:02d}.mp3"
        audio_path = os.path.join("flow_assets/audio", audio_name)
        
        if idx % 3 == 1:
            character = "Customer"
            emotion = "Frustrated & Demanding Resolution"
        elif idx % 3 == 2:
            character = "Bank Grievance Officer"
            emotion = "Overpolite & Bureaucratic Delay"
        else:
            character = "AI Supervisor Agent"
            emotion = "Authoritative Regulatory Intervention"

        text = f"Dialogue placeholder for {character} in scene {idx}"
        accent_tld = ROLE_ACCENTS[character]
        
        # Generate audio via gTTS
        generate_voice_gtts(text, audio_path, tld=accent_tld)
        
        # Motion prompt for Google Flow
        flow_prompt = (
            f"9:16 high-resolution 2D animation. Character: {character}. "
            f"Emotion: {emotion}. Action: Speaking dialogue naturally. "
            f"Camera: Cinematic push-in zoom with natural eye blinks and lip sync."
        )
        
        manifest.append({
            "scene_number": idx,
            "character": character,
            "dialogue_text": text,
            "image_file": image_name,
            "audio_file": audio_name,
            "google_flow_prompt": flow_prompt
        })

    # Save CSV Manifest for Excel
    csv_path = "flow_assets/google_flow_manifest.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)
        
    print(f"\n🎉 SUCCESS! Extracted {len(cropped_panels)} panel images into 'flow_assets/images/'")
    print(f"📊 Excel Manifest created: {csv_path}")

if __name__ == "__main__":
    main()