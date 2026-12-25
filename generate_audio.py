import asyncio
import json
import os
import edge_tts

# 1. ARCHETYPE BASE VOICE CONFIGURATION
ARCHETYPE_VOICES = {
    "ramu":  "en-IN-PrabhatNeural",  # Innocent male voice
    "sanju": "hi-IN-MadhurNeural",   # Slick male voice
    "madhu": "en-IN-NeerjaNeural",   # Commanding female voice
    "trainee": "en-IN-PrabhatNeural"   # Polite male voice
}

# 2. EMOTION & STYLE PRESETS (Rate & Pitch tweaks)
FEELING_PRESETS = {
    "innocent_earnest":   {"rate": "+0%",   "pitch": "+15Hz"},
    "innocent_confused":  {"rate": "-5%",   "pitch": "+20Hz"},
    "slick_dodging":      {"rate": "+15%",  "pitch": "+0Hz"},
    "slick_overconfident":{"rate": "+20%",  "pitch": "+5Hz"},
    "commanding_leader":  {"rate": "+5%",   "pitch": "+0Hz"},
    "polite_absurd":      {"rate": "-10%",  "pitch": "+10Hz"},
    "default":            {"rate": "+0%",   "pitch": "+0Hz"}
}

async def generate_single_master_audio():
    if not os.path.exists("script.json"):
        print("❌ Error: script.json file not found in current directory!")
        return

    with open("script.json", "r", encoding="utf-8") as f:
        script_data = json.load(f)

    print(f"🎬 Processing {len(script_data)} dialogue lines into ONE single MP3 file...\n")

    master_audio_bytes = bytearray()

    for line in script_data:
        line_id = line.get("id")
        archetype = line.get("archetype", "ramu").lower()
        character_name = line.get("character_name", "Character")
        feeling = line.get("feeling", "default")
        text = line.get("text", "")

        voice = ARCHETYPE_VOICES.get(archetype, "en-IN-PrabhatNeural")
        modulation = FEELING_PRESETS.get(feeling, FEELING_PRESETS["default"])
        rate = modulation["rate"]
        pitch = modulation["pitch"]

        print(f"🎙️ Line {line_id}: [{character_name}] ({archetype.upper()} | {feeling})")

        # Retry loop to guarantee non-corrupt audio download
        line_audio_bytes = b""
        for attempt in range(1, 4):
            try:
                communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        line_audio_bytes += chunk["data"]
                
                if len(line_audio_bytes) > 0:
                    break
            except Exception as e:
                print(f"   ⚠️ Network glitch (Attempt {attempt}/3), retrying...")
                await asyncio.sleep(1)

        if len(line_audio_bytes) == 0:
            print(f"   ❌ Failed to fetch audio for Line {line_id} after 3 attempts.")
        else:
            master_audio_bytes.extend(line_audio_bytes)
            print(f"   ✅ Added line {line_id} to master track ({len(line_audio_bytes)} bytes).")

    # Save all combined audio into one single MP3 file
    output_filename = "full_dialogue.mp3"
    with open(output_filename, "wb") as f:
        f.write(master_audio_bytes)

    print(f"\n🎉 SUCCESS! Generated single master file: {output_filename}")
    print("👉 You can now drag 'full_dialogue.mp3' directly into CapCut!")

if __name__ == "__main__":
    asyncio.run(generate_single_master_audio())