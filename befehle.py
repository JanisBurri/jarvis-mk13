import urllib.request, urllib.parse, subprocess, pyautogui, threading, webbrowser, datetime, pygame, random, ctypes, time, glob, os

musik_laeuft = musik_pausiert = False

def musik(befehl, sprechen, ki, ffmpeg_pfad):
    global musik_laeuft, musik_pausiert
    such = (ki(befehl, "Extrahiere nur Songtitel und Künstler. Antworte NUR mit Songtitel und Künstler.") or befehl.replace("spiele", "").replace("spiel", "")).replace("\"", "").replace("'", "").strip()
    sprechen(f"Suche und spiele {such} im Hintergrund.")
    def run():
        global musik_laeuft, musik_pausiert
        try:
            pygame.mixer.music.stop(); pygame.mixer.music.unload()
            for alt in glob.glob("song_temp.*"):
                try: os.remove(alt)
                except: pass
            subprocess.run(["py", "-m", "yt_dlp", "--ffmpeg-location", ffmpeg_pfad, "-x", "--audio-format", "mp3", "-o", "song_temp.%(ext)s", f"ytsearch1:{such} audio"], creationflags=0x08000000, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists("song_temp.mp3"):
                pygame.mixer.music.load("song_temp.mp3"); pygame.mixer.music.set_volume(0.45); pygame.mixer.music.play()
                musik_laeuft = True; musik_pausiert = False
        except: pass
    threading.Thread(target=run, daemon=True).start()

def pause_play():
    global musik_laeuft, musik_pausiert
    if musik_laeuft:
        if musik_pausiert: pygame.mixer.music.unpause(); musik_pausiert = False
        else: pygame.mixer.music.pause(); musik_pausiert = True
        return
    ctypes.windll.user32.keybd_event(0xB3, 0, 0, 0); time.sleep(0.05); ctypes.windll.user32.keybd_event(0xB3, 0, 2, 0)

def ausfuehren(b, sprechen, ki, chat_ki, gedaechtnis, ffmpeg_pfad, benutzer):
    global musik_laeuft, musik_pausiert
    def pos_setzen(code, ansage):
        with open("hud_status.txt", "w", encoding="utf-8") as f: f.write(f"POS|{code}")
        time.sleep(0.12); sprechen(ansage)

    if any(w in b for w in ["reset", "standardposition", "zurück auf anfang", "ursprungsposition"]): pos_setzen("RESET", "Kehre auf Standardposition oben links zurück.")
    elif any(w in b for w in ["obere rechte", "rechts oben", "oben rechts"]): pos_setzen("OR", "Wechsle in die obere rechte Ecke.")
    elif any(w in b for w in ["obere linke", "links oben", "oben links"]): pos_setzen("OL", "Wechsle in die obere linke Ecke.")
    elif any(w in b for w in ["untere rechte", "rechts unten", "unten rechts"]): pos_setzen("UR", "Wechsle in die untere rechte Ecke.")
    elif any(w in b for w in ["untere linke", "links unten", "unten links"]): pos_setzen("UL", "Wechsle in die untere linke Ecke.")
    elif "mitte" in b or "zentrum" in b: pos_setzen("MITTE", "Positioniere mich in der Bildschirmmitte.")
    elif "nach rechts" in b or "rechte seite" in b: pos_setzen("RECHTS", "Wechsle an den rechten Bildschirmrand.")
    elif "nach links" in b or "linke seite" in b: pos_setzen("LINKS", "Wechsle an den linken Bildschirmrand.")
    elif "nach oben" in b: pos_setzen("OBEN", "Wechsle an den oberen Bildschirmrand.")
    elif "nach unten" in b: pos_setzen("UNTEN", "Wechsle an den unteren Bildschirmrand.")
    elif "systemstatus" in b or "system status" in b or "diagnose" in b:
        try:
            out = subprocess.check_output('powershell -c "$cpu=(Get-CimInstance Win32_Processor).LoadPercentage; $os=Get-CimInstance Win32_OperatingSystem; $ram=[math]::Round(($os.TotalVisibleMemorySize-$os.FreePhysicalMemory)/$os.TotalVisibleMemorySize*100); Write-Output \\"$cpu|$ram\\""', creationflags=0x08000000).decode().strip()
            cpu, ram = out.split("|")
            sprechen(f"Alle Systeme arbeiten optimal, {benutzer}. Prozessor bei {cpu} Prozent, Arbeitsspeicher bei {ram} Prozent.")
        except: sprechen(f"Alle Systeme sind online und betriebsbereit, {benutzer}.")
    elif "vergiss alles" in b or "gedächtnis löschen" in b: gedaechtnis.clear(); sprechen("Mein Gesprächsgedächtnis wurde geleert.")
    elif any(w in b for w in ["spiele ", "spiel "]) and not any(w in b for w in ["weiter", "abspielen"]): musik(b, sprechen, ki, ffmpeg_pfad)
    elif "musik aus" in b or "lied aus" in b: pygame.mixer.music.stop(); musik_laeuft = musik_pausiert = False; sprechen("Musik beendet.")
    elif any(w in b for w in ["wie spät", "uhrzeit", "was ist für zeit", "wie viel uhr"]): sprechen(f"Es ist {datetime.datetime.now().strftime('%H:%M')} Uhr.")
    elif "datum" in b or "welcher tag" in b:
        tage = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        n = datetime.datetime.now(); sprechen(f"Heute ist {tage[n.weekday()]}, der {n.strftime('%d.%m.%Y')}.")
    elif "wetter" in b:
        try: sprechen(f"Das Wetter in Beringen ist aktuell {urllib.request.urlopen('https://' + 'wttr.in/Beringen?format=%C+bei+%t&lang=de', timeout=4).read().decode('utf-8').strip()}.")
        except: sprechen("Ich konnte das Wetter gerade nicht abrufen.")
    elif "timer" in b:
        z = [int(s) for s in b.split() if s.isdigit()]
        if z:
            sek = z[0] if "sekunde" in b else z[0]*60
            threading.Thread(target=lambda: (time.sleep(sek), sprechen("Achtung, dein Timer ist abgelaufen.")), daemon=True).start()
            sprechen(f"Timer auf {z[0]} {'Sekunden' if 'sekunde' in b else 'Minuten'} gestellt.")
    elif "münze" in b or "kopf oder zahl" in b: sprechen(f"Es ist {random.choice(['Kopf', 'Zahl'])}.")
    elif "würfel" in b: sprechen(f"Du hast eine {random.randint(1, 6)} gewürfelt.")
    elif "überspring" in b or "nächstes lied" in b: pyautogui.press("nexttrack"); sprechen("Nächstes Lied.")
    elif "vorheriges lied" in b or "zurück" in b: pyautogui.press("prevtrack"); sprechen("Vorheriges Lied.")
    elif any(w in b for w in ["stop", "stopp", "pause", "weiter", "play", "abspielen"]): pause_play(); sprechen("Alles klar.")
    elif "lauter" in b:
        if musik_laeuft: pygame.mixer.music.set_volume(min(1.0, pygame.mixer.music.get_volume()+0.15))
        else: pyautogui.press("volumeup", presses=5)
        sprechen("Mache lauter.")
    elif "leiser" in b:
        if musik_laeuft: pygame.mixer.music.set_volume(max(0.05, pygame.mixer.music.get_volume()-0.15))
        else: pyautogui.press("volumedown", presses=5)
        sprechen("Mache leiser.")
    elif "ton aus" in b or "stumm" in b: pyautogui.press("volumemute")
    elif "schedule" in b: sprechen("Starte Schedule 1."); webbrowser.open("steam://rungameid/3164500")
    elif "fortnite" in b: sprechen("Starte Fortnite."); webbrowser.open("com.epicgames.launcher://apps/Fortnite?action=launch&silent=true")
    elif "spotify" in b: sprechen("Öffne Spotify."); subprocess.Popen(["explorer.exe", r"shell:AppsFolder\SpotifyAB.SpotifyMusic_zpdnekdrzrea0!Spotify"])
    elif "youtube" in b: sprechen("Öffne YouTube."); webbrowser.open("https://" + "www." + "youtube" + ".com")
    elif "rechner" in b: sprechen("Öffne den Taschenrechner."); subprocess.Popen(["calc.exe"])
    elif "öffne " in b:
        roh = b.split("öffne ", 1)[1].strip()
        app = ki(roh, "Korrigiere Tippfehler im Namen. Antworte NUR mit dem Namen.") or roh
        sprechen(f"Öffne {app}."); pyautogui.press("win"); time.sleep(0.8); pyautogui.write(app, interval=0.05); time.sleep(0.8); pyautogui.press("enter")
    elif "suche nach " in b or "google " in b:
        q = b.replace("suche nach ", "").replace("google ", "").strip()
        sprechen(f"Suche nach {q}."); webbrowser.open("https://" + "www." + "google" + ".com/search?q=" + urllib.parse.quote(q))
    elif "clip" in b: pyautogui.hotkey("win", "alt", "g"); sprechen("Clip gespeichert.")
    elif "screenshot" in b: pyautogui.screenshot(f"screenshot_{int(time.time())}.png"); sprechen("Screenshot gespeichert.")
    elif "fenster schließen" in b or "fenster schliessen" in b: sprechen("Schließe Fenster."); pyautogui.hotkey("alt", "f4")
    elif "desktop zeigen" in b or "minimieren" in b: sprechen("Zeige Desktop."); pyautogui.hotkey("win", "d")
    elif "pc sperren" in b: sprechen("Sperre PC."); ctypes.windll.user32.LockWorkStation()
    else: sprechen(chat_ki(b))
