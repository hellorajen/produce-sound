#filename: update_dialogue_and_audio.py
#purpose: Updates the comic dialogue and regenerates TTS audio for each panel in the Google Flow manifest.

import csv
import os
from gtts import gTTS

# --- ACTUAL COMIC DIALOGUE SCRIPT ---
COMIC_STORY = [
    # Scene 1-3
    ("Customer", "Where is my money? My transfer failed 5 days ago and my account is locked!", "co.in"),
    ("Bank Grievance Officer", "Rest assured sir! As per standard bank policy, our resolution SLA is 30 working days.", "co.uk"),
    ("AI Supervisor Agent", "Supervisory Reference Token (SRT) issued at Second Zero! Internal SLA clock resets are prohibited.", "com"),
    
    # Scene 4-6
    ("Customer", "Every time I call customer care, they give me a new ticket number and ask me to wait another week!", "co.in"),
    ("Bank Grievance Officer", "Sir, your ticket was transferred to the core banking division. The previous timeline no longer applies.", "co.uk"),
    ("AI Supervisor Agent", "Immutable lineage verified. Cross-boundary ticket transfers do not pause regulatory escalation timers.", "com"),
    
    # Scene 7-9
    ("Customer", "I cannot pay my rent because your system crashed during the transaction!", "co.in"),
    ("Bank Grievance Officer", "We deeply apologize for the inconvenience! Kindly submit Form 4B at your home branch.", "co.uk"),
    ("AI Supervisor Agent", "Personal Customer Assistant (PCA) has compiled SHA-256 diagnostic proof. No manual form required.", "com"),
    
    # Scene 10-12
    ("Customer", "You have been telling me to visit the branch for two weeks!", "co.in"),
    ("Bank Grievance Officer", "Our backend servers are currently undergoing routine maintenance. Please check back later.", "co.uk"),
    ("AI Supervisor Agent", "Dormant supervision status changed to ACTIVE. 72-hour statutory window expiring.", "com"),

    # Scene 13-15
    ("Customer", "I am lodging a formal complaint with the Banking Ombudsman right now!", "co.in"),
    ("Bank Grievance Officer", "Sir, without internal bank closure clearance, external regulatory complaints cannot be processed.", "co.uk"),
    ("AI Supervisor Agent", "False. Mutual-consent closure missing. Case automatically routed to Central Bank Human Supervisor.", "com"),

    # Scene 16-18
    ("Customer", "Finally! An independent authority is reviewing my exact timeline!", "co.in"),
    ("Bank Grievance Officer", "Wait... how does the regulator have access to our internal helpdesk timestamps?", "co.uk"),
    ("AI Supervisor Agent", "SRT token hash locks event lineage at second zero. Institutional narrative control terminated.", "com"),

    # Scene 19-20
    ("Customer", "My funds have been restored! The transparent AI audit trail saved weeks of runaround.", "co.in"),
    ("AI Supervisor Agent", "Case closed with mutual customer consent. System accountability restored.", "com"),
]

def update_manifest_and_audio():
    csv_input = "flow_assets/google_flow_manifest.csv"
    if not os.path.exists(csv_input):
        print("❌ Could not find google_flow_manifest.csv in flow_assets/")
        return

    # Read existing panel image paths
    rows = []
    with open(csv_input, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print("🎙️ Re-generating audio clips with actual comic dialogue...")
    
    updated_rows = []
    for idx, row in enumerate(rows):
        # Pick matching dialogue line (loops story if panel count > story lines)
        story_idx = idx % len(COMIC_STORY)
        character, dialogue, tld = COMIC_STORY[story_idx]
        
        audio_name = f"voice_scene_{idx+1:02d}.mp3"
        audio_path = os.path.join("flow_assets/audio", audio_name)

        # Generate actual TTS voice audio
        tts = gTTS(text=dialogue, lang="en", tld=tld, slow=False)
        tts.save(audio_path)
        print(f"  🔊 [{character}] Generated: {audio_name}")

        # Update row entries
        row["character"] = character
        row["dialogue_text"] = dialogue
        row["audio_file"] = audio_name
        row["google_flow_prompt"] = (
            f"9:16 high-resolution 2D comic animation. Character: {character}. "
            f"Action: Speaking dialogue passionately. Camera: Cinematic push-in zoom, "
            f"natural eye blinks and lip sync matching audio."
        )
        updated_rows.append(row)

    # Save updated CSV manifest
    with open(csv_input, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(updated_rows[0].keys()))
        writer.writeheader()
        writer.writerows(updated_rows)

    print("\n🎉 SUCCESS! Updated dialogue & audio for all scenes in 'flow_assets/'!")

if __name__ == "__main__":
    update_manifest_and_audio()