import urllib.request, os, subprocess, time, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://githubusercontent.com"
DATEIEN = ["hud.py", "eingabe.py", "jarvis.pyw", "befehle.py", "Jarvis_Hintergrund.bat"]
subprocess.run(["taskkill", "/f", "/im", "pythonw.exe"], stderr=subprocess.DEVNULL)
time.sleep(0.5)
for datei in DATEIEN:
    try: urllib.request.urlretrieve(f"{REPO}/{datei}", datei)
    except: pass
PW = sys.executable.replace("python.exe", "pythonw.exe")
subprocess.Popen([PW, "jarvis.pyw"], creationflags=0x08000000)
