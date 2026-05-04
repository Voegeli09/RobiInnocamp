import google.genai as genai
import speech_recognition as sr
import pyttsx3
import time
import os
import csv

# --- KONFIGURATION ---
MY_API_KEY = "AIzaSyBrpriDC78mnG1697Gzv1HUlZtmxoA8vos" 

try:
    client = genai.Client(api_key=MY_API_KEY)
    MODEL_ID = "gemini-2.5-flash" 
    print(f"[SYSTEM]: Client bereit.")
except Exception as e:
    print(f"[FEHLER]: {e}")

def log_zu_csv(title, description):
    """Speichert die Daten im Format: id;title;description;location;likes"""
    try:
        datei = "kummerkasten.csv"
        existiert = os.path.isfile(datei)
        eindeutige_id = int(time.time())
        location = "Universität"
        likes = 0
        
        with open(datei, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            if not existiert:
                writer.writerow(["id", "title", "description", "location", "likes"])
            writer.writerow([eindeutige_id, title.strip(), description.strip(), location, likes])
    except Exception as e:
        print(f"CSV-Fehler: {e}")

def sag_was(text):
    """Sprachausgabe mit Fokus auf eine männliche Stimme."""
    if not text: return
    # Eventuelle Trennzeichen aus der KI-Antwort für die Sprache entfernen
    text = text.replace("|", "").strip()
    print(f"\n[BOT]: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 145)
        voices = engine.getProperty('voices')
        
        ausgewaehlte_stimme = None
        
        # 1. Suche gezielt nach deutschen männlichen Stimmen
        for voice in voices:
            if "German" in voice.name or "DE" in voice.id:
                # Prüfe auf typische Namen oder Bezeichnungen
                if "male" in voice.name.lower() or "stefan" in voice.name.lower():
                    ausgewaehlte_stimme = voice.id
                    break
        
        # 2. Fallback: Wenn keine explizit männliche gefunden wurde, nimm die zweite Stimme
        if not ausgewaehlte_stimme and len(voices) > 1:
            ausgewaehlte_stimme = voices[1].id
        elif not ausgewaehlte_stimme:
            ausgewaehlte_stimme = voices[0].id

        engine.setProperty('voice', ausgewaehlte_stimme)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"Sprachfehler: {e}")

def zuhoeren():
    """Optimiert, um den Satzanfang nicht zu verschlucken."""
    recognizer = sr.Recognizer()
    
    # Feintuning für schnellere Reaktion
    recognizer.pause_threshold = 1.2
    recognizer.phrase_threshold = 0.1  # Reagiert sofort bei Ton
    
    with sr.Microphone() as source:
        # Längere Pause nach dem Sprechen des Bots, damit Hardware umschalten kann
        print("\n--- Moment, Mikrofon wird vorbereitet... ---")
        time.sleep(1.5) 
        
        # Ganz kurze Kalibrierung der Umgebungsgeräusche
        recognizer.adjust_for_ambient_noise(source, duration=0.2)
        
        print("--- Ich höre JETZT zu... (Sprich deutlich) ---")
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
            text = recognizer.recognize_google(audio, language="de-DE")
            print(f"[DU]: {text}")
            return text
        except:
            return None

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("========================================")
    print("      UNI-KUMMERKASTEN PRO v3.2         ")
    print("========================================")
    
    sag_was("Hallo. Ich bin der Albert der Universität. Was beschäftigt dich?")

    while True:
        nutzer_input = zuhoeren()
        
        if nutzer_input:
            if any(wort in nutzer_input.lower() for wort in ["stopp", "beenden", "tschüss"]):
                sag_was("Auf Wiedersehen. Viel Erfolg im Studium.")
                break
            
            prompt = (
                f"Nutzer sagt: '{nutzer_input}'. "
                "Reagiere wie folgt (getrennt durch '|'): "
                "1. Ein Titel (max 3 Wörter) | "
                "2. Eine kurze Beschreibung des Problems (1 Satz) | "
                "3. Eine empathische Antwort an den Nutzer (max 2 Sätze)."
            )
            
            try:
                response = client.models.generate_content(model=MODEL_ID, contents=prompt)
                inhalt = response.text
                
                parts = inhalt.split("|")
                if len(parts) >= 3:
                    ki_title = parts[0]
                    ki_description = parts[1]
                    ki_antwort = parts[2]
                    
                    log_zu_csv(ki_title, ki_description)
                    sag_was(ki_antwort.strip())
                else:
                    log_zu_csv("Unbekannt", nutzer_input)
                    sag_was(inhalt)
            except:
                sag_was("Ich höre dir zu.")
        else:
            print("... (Warte auf Spracheingabe) ...")

if __name__ == "__main__":
    main()