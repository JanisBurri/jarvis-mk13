import os, threading, speech_recognition as sr, imageio_ffmpeg, subprocess, datetime, asyncio, edge_tts, pygame, random, math, struct, wave, time
from groq import Groq
import befehle

os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in ["hud_status.txt", "cmd_trigger.txt"]:
    try: os.remove(f)
    except: pass

BENUTZER_NAME = "Sir"
GROQ_API_KEY = "DEIN_GROQ_API_KEY_HIER"
KI_MODELL = "qwen/qwen3.8-27b"

pygame.mixer.init()
FFMPEG_PFAD = imageio_ffmpeg.get_ffmpeg_exe()
gedaechtnis, geduckte_sessions, alt_vol = [], [], None
client = Groq(api_key=GROQ_API_KEY, timeout=10.0)
subprocess.Popen([r"C:\Users\janis\AppData\Local\Python\pythoncore-3.12-64\pythonw.exe", os.path.abspath("hud.py")], creationflags=0x08000000)

def system_sound(hoch=True):
    pfad = "powerup_sfx.wav" if hoch else "shutdown_sfx.wav"
    if not os.path.exists(pfad):
        with wave.open(pfad, "w") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(44100)
            daten = bytearray()
            for i in range(59535):
                t = i / 44100.0; p = (t / 1.35) if hoch else (1.0 - t / 1.35)
                env = math.sin(min(1.0, t / 0.05) * 1.5708) * math.sin(min(1.0, (1.35 - t) / 0.08) * 1.5708)
                val = int(26000 * env * (0.65 * math.sin(6.2832 * (110 + 670 * (p ** 1.8)) * t) + 0.35 * math.sin(6.2832 * (40 + 120 * (p ** 1.4)) * t)))
                daten.extend(struct.pack("<h", max(-32768, min(32767, val))))
            wf.writeframes(daten)
    try:
        k = pygame.mixer.Sound(pfad).play()
        while k and k.get_busy(): time.sleep(0.03)
    except: pass

def audio_leiser(aktiv=True):
    global geduckte_sessions, alt_vol
    try:
        if aktiv and pygame.mixer.music.get_busy():
            if alt_vol is None: alt_vol = pygame.mixer.music.get_volume()
            pygame.mixer.music.set_volume(alt_vol * 0.22)
        elif not aktiv and alt_vol is not None: pygame.mixer.music.set_volume(alt_vol); alt_vol = None
    except: pass

def bubble(txt="Ich höre zu..."):
    try:
        with open("hud_status.txt", "w", encoding="utf-8") as f: f.write(txt)
    except: pass

WOERTER = ["jarvis", "jarwis", "javis", "ja bis", "ja wis", "jahres", "travis", "service", "charvis", "chavis", "jarv", "javes", "ja was", "hey jarvis"]
AUSSPRACHE = {"z. b.": "zum Beispiel", "z.b.": "zum Beispiel", "ca.": "circa", "usw.": "und so weiter", "schedule": "Skedjul", "spotify": "Spottifei", "fortnite": "Fortneit"}

def clean(t):
    if "</think>" in t: t = t.split("</think>")[-1]
    for z in ["*", "#", "\"", "'", "(", ")", "[", "]", "\n", "\r", "- "]: t = t.replace(z, " ")
    for f, r in AUSSPRACHE.items(): t = t.replace(f, r).replace(f.capitalize(), r)
    return " ".join(t.split()).strip()

def ki(prompt, sys_msg):
    try:
        res = client.chat.completions.create(model=KI_MODELL, messages=[{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt}])
        return clean(res.choices[0].message.content.strip())
    except: return ""

def chat_ki(frage):
    global gedaechtnis
    sys_msg = f"Du bist J.A.R.V.I.S. Sprich den Nutzer immer mit {BENUTZER_NAME} an und sieze ihn. Antworte souverän auf Deutsch in 2 bis 4 Sätzen ohne Sonderzeichen."
    gedaechtnis = (gedaechtnis + [{"role": "user", "content": frage}])[-10:]
    try:
        res = client.chat.completions.create(model=KI_MODELL, messages=[{"role": "system", "content": sys_msg}] + gedaechtnis)
        ant = res.choices[0].message.content.strip()
        gedaechtnis.append({"role": "assistant", "content": ant})
        return clean(ant)
    except: return "Entschuldigung, Sir, die Verbindung zur KI ist gestört."

async def _tts(t, d): await edge_tts.Communicate(t, "de-DE-KillianNeural", rate="+10%").save(d)

def sprechen(t, wieder_laut=True):
    s = clean(t); d = f"tts_{int(time.time()*1000)}.mp3"
    audio_leiser(True)
    try:
        asyncio.run(_tts(s, d))
        bubble(f"SPEAK|{os.path.abspath(d)}|{s}")
        k = pygame.mixer.Sound(d).play()
        while k and k.get_busy(): time.sleep(0.05)
    finally:
        if wieder_laut: audio_leiser(False)
        bubble("HIDE")
        if os.path.exists(d):
            try: os.remove(d)
            except: pass

r = sr.Recognizer(); r.dynamic_energy_threshold = False; r.energy_threshold = 45; r.pause_threshold = 0.55; r.non_speaking_duration = 0.2
STOP_LISTEN = False

def hoeren(kurz=False):
    global STOP_LISTEN
    with sr.Microphone() as src:
        try: audio = r.listen(src, timeout=5 if kurz else None, phrase_time_limit=10)
        except: return ""
    if STOP_LISTEN and not kurz:
        STOP_LISTEN = False
        return ""
    try:
        with open("mic_raw.wav", "wb") as f: f.write(audio.get_wav_data())
        subprocess.run([FFMPEG_PFAD, "-y", "-i", "mic_raw.wav", "-af", "volume=14dB", "mic_boost.wav"], creationflags=0x08000000, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open("mic_boost.wav", "rb") as f:
            return client.audio.transcriptions.create(file=("mic_boost.wav", f.read()), model="whisper-large-v3-turbo", language="de").text.lower().strip()
    except:
        try: return r.recognize_google(audio, language="de-DE").lower()
        except: return ""

system_sound(hoch=True)
h = datetime.datetime.now().hour
g = "Guten Morgen" if 5 <= h < 12 else ("Guten Nachmittag" if 12 <= h < 18 else "Guten Abend")
sprechen(f"{g}, {BENUTZER_NAME}. Alle Systeme sind hochgefahren. Was ist meine erste Aufgabe?")

WAKE_EVENT = threading.Event()

def _watch_txt():
    global STOP_LISTEN
    while True:
        if os.path.exists("cmd_trigger.txt"):
            try:
                tr = open("cmd_trigger.txt", encoding="utf-8").read().strip()
                os.remove("cmd_trigger.txt")
                if tr.startswith("TEXT|"):
                    b = tr.split("|", 1)[1].lower().strip(" ,.!?")
                    if b:
                        bubble(f"Befehl: {b}")
                        if any(w in b for w in ["auf wiedersehen", "wiedersehen", "tschüss", "gute nacht", "beenden", "abschalten"]):
                            sprechen(f"Auf Wiedersehen, {BENUTZER_NAME}. Systeme werden heruntergefahren.", wieder_laut=False)
                            system_sound(hoch=False); audio_leiser(False); bubble("EXIT"); time.sleep(0.3); os._exit(0)
                        befehle.ausfuehren(b, sprechen, ki, chat_ki, gedaechtnis, FFMPEG_PFAD, BENUTZER_NAME)
                        audio_leiser(False); bubble("HIDE")
                elif tr == "RESTART":
                    sprechen("Systeme werden neu gestartet, Sir.", wieder_laut=False); bubble("EXIT"); time.sleep(0.6); subprocess.Popen([r"C:\Users\janis\AppData\Local\Python\pythoncore-3.12-64\pythonw.exe", os.path.abspath("jarvis.pyw")], creationflags=0x08000000); os._exit(0)
                elif tr == "WAKE":
                    STOP_LISTEN = True
                    WAKE_EVENT.set()
                    bubble("Ich höre zu...")
            except: pass
        time.sleep(0.05)
threading.Thread(target=_watch_txt, daemon=True).start()

while True:
    aktiv, b, gesagt = False, "", ""
    if WAKE_EVENT.is_set():
        WAKE_EVENT.clear(); aktiv = True
    else:
        gesagt = hoeren()
        if WAKE_EVENT.is_set():
            WAKE_EVENT.clear(); aktiv = True
    if not aktiv:
        for w in WOERTER:
            if w in gesagt:
                aktiv = True; teile = gesagt.split(w, 1)
                b = teile.pop().strip(" ,.!?") if len(teile) > 1 else ""; break
    if not aktiv: continue
    if not b:
        sprechen("Ja, Sir?", wieder_laut=False); bubble("Ich höre zu...")
        b = hoeren(True).strip(" ,.!?")
        if not b: audio_leiser(False); bubble("HIDE"); continue
    bubble(f"Befehl: {b}")
    if any(w in b for w in ["auf wiedersehen", "wiedersehen", "tschüss", "tschüs", "gute nacht", "beenden", "schlafen", "abschalten"]):
        pygame.mixer.music.stop()
        sprechen(f"Auf Wiedersehen, {BENUTZER_NAME}. Systeme werden heruntergefahren.", wieder_laut=False)
        system_sound(hoch=False); audio_leiser(False); bubble("EXIT"); time.sleep(0.3); os._exit(0)
    befehle.ausfuehren(b, sprechen, ki, chat_ki, gedaechtnis, FFMPEG_PFAD, BENUTZER_NAME)
    audio_leiser(False); bubble("HIDE")
