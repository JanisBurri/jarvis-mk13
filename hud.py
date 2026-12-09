import tkinter as tk, imageio_ffmpeg, subprocess, struct, math, time, threading, os, sys, random

os.chdir(os.path.dirname(os.path.abspath(__file__)))
time.sleep(0.35)
if os.path.exists("mainframe_active.flag"): os._exit(0)
try: os.remove("eingabe_active.flag")
except: pass

PW = sys.executable.replace("python.exe", "pythonw.exe")
START_T = time.time()
T = "#010203"

SZ = 165
if os.path.exists("hud_size.txt"):
    try: SZ = max(90, min(340, int(open("hud_size.txt").read().strip())))
    except: pass

root = tk.Tk()
root.overrideredirect(True); root.attributes("-topmost", True); root.attributes("-transparentcolor", T); root.attributes("-alpha", 0.96)
root.configure(bg=T); root.geometry(f"{SZ}x{SZ}+24+24")
c = tk.Canvas(root, width=SZ, height=SZ, bg=T, highlightthickness=0); c.pack()

menu_win, lbl_sz = None, None

def set_size(new_sz):
    global SZ
    new_sz = max(90, min(340, int(new_sz)))
    if new_sz == SZ: return
    old_cx, old_cy = root.winfo_x() + SZ // 2, root.winfo_y() + SZ // 2
    SZ = new_sz
    c.config(width=SZ, height=SZ)
    nx, ny = max(0, old_cx - SZ // 2), max(0, old_cy - SZ // 2)
    root.geometry(f"{SZ}x{SZ}+{nx}+{ny}")
    try: open("hud_size.txt", "w").write(str(SZ))
    except: pass
    if lbl_sz is not None:
        try: lbl_sz.config(text=f"{SZ}px")
        except: pass

def on_wheel(e):
    set_size(SZ + (12 if e.delta > 0 else -12))

def close_menu(e=None):
    global menu_win, lbl_sz
    if menu_win is not None:
        try: menu_win.destroy()
        except: pass
        menu_win, lbl_sz = None, None

def act_abstellen():
    close_menu()
    with open("cmd_trigger.txt", "w", encoding="utf-8") as f: f.write("TEXT|auf wiedersehen")

def act_neustart():
    close_menu()
    with open("cmd_trigger.txt", "w", encoding="utf-8") as f: f.write("RESTART")

def open_menu():
    global menu_win, lbl_sz
    if menu_win is not None:
        close_menu(); return
    mw = tk.Toplevel(root); menu_win = mw
    mw.overrideredirect(True); mw.attributes("-topmost", True); mw.attributes("-transparentcolor", T); mw.attributes("-alpha", 0.96)
    mw.configure(bg=T)
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    mx = root.winfo_x() + SZ - 8 if root.winfo_x() + SZ + 190 < sw else max(10, root.winfo_x() - 185)
    my = max(10, min(sh - 165, root.winfo_y() + max(10, SZ // 2 - 75)))
    mw.geometry(f"186x152+{mx}+{my}")
    mc = tk.Canvas(mw, width=186, height=152, bg=T, highlightthickness=0); mc.pack()
    mc.create_polygon(12, 2, 174, 2, 184, 12, 184, 140, 174, 150, 12, 150, 2, 140, 2, 12, fill="#041322", outline="#00e5ff", width=2)
    mc.create_text(16, 16, text="◈ SYSTEM-MENÜ", fill="#80f7ff", font=("Consolas", 8, "bold"), anchor="w")
    mc.create_text(170, 16, text="✕", fill="#ffffff", font=("Consolas", 9, "bold"), anchor="e", tags="cls")
    mc.tag_bind("cls", "<Button-1>", close_menu)

    bm = tk.Button(mw, text="−", command=lambda: set_size(SZ - 15), bg="#082842", fg="#ccf9ff", activebackground="#00e5ff", activeforeground="#020812", font=("Consolas", 10, "bold"), relief="flat", bd=0, cursor="hand2")
    bp = tk.Button(mw, text="+", command=lambda: set_size(SZ + 15), bg="#082842", fg="#ccf9ff", activebackground="#00e5ff", activeforeground="#020812", font=("Consolas", 10, "bold"), relief="flat", bd=0, cursor="hand2")
    lbl_sz = tk.Label(mw, text=f"{SZ}px", bg="#041322", fg="#80f7ff", font=("Consolas", 8, "bold"))
    bm.place(x=14, y=34, width=42, height=26)
    lbl_sz.place(x=60, y=34, width=66, height=26)
    bp.place(x=130, y=34, width=42, height=26)

    b1 = tk.Button(mw, text="◈ NEUSTART", command=act_neustart, bg="#082842", fg="#ccf9ff", activebackground="#00e5ff", activeforeground="#020812", font=("Consolas", 9, "bold"), relief="flat", bd=0, cursor="hand2")
    b2 = tk.Button(mw, text="⏻ ABSTELLEN", command=act_abstellen, bg="#3b061d", fg="#ffcce6", activebackground="#ff007f", activeforeground="#ffffff", font=("Consolas", 9, "bold"), relief="flat", bd=0, cursor="hand2")
    b1.bind("<Enter>", lambda e: b1.config(bg="#00e5ff", fg="#020812"))
    b1.bind("<Leave>", lambda e: b1.config(bg="#082842", fg="#ccf9ff"))
    b2.bind("<Enter>", lambda e: b2.config(bg="#ff007f", fg="#ffffff"))
    b2.bind("<Leave>", lambda e: b2.config(bg="#3b061d", fg="#ffcce6"))
    b1.place(x=14, y=68, width=158, height=32)
    b2.place(x=14, y=106, width=158, height=32)
    mw.bind("<Escape>", close_menu)

drag = {"x": 0, "y": 0, "moved": False, "t": 0.0}
def on_down(e): drag.update({"x": e.x_root, "y": e.y_root, "wx": root.winfo_x(), "wy": root.winfo_y(), "moved": False})
def on_move(e):
    dx, dy = e.x_root - drag["x"], e.y_root - drag["y"]
    if abs(dx) > 10 or abs(dy) > 10: drag["moved"] = True; close_menu()
    if drag["moved"]: root.geometry(f"+{drag['wx']+dx}+{drag['wy']+dy}")
def on_up(e):
    if drag["moved"] or (time.time() - START_T < 1.2): drag["t"] = 0.0; return
    now = time.time()
    if drag["t"] > 0.0 and (now - drag["t"]) < 0.42:
        drag["t"] = 0.0; close_menu()
        with open("eingabe_active.flag", "w") as f: f.write("1")
        subprocess.Popen([PW, "eingabe.py", str(root.winfo_x() + SZ // 2), str(root.winfo_y() + SZ // 2)], creationflags=0x08000000)
    else: drag["t"] = now; root.after(430, do_single)
def do_single():
    if drag["t"] != 0.0: drag["t"] = 0.0; open_menu()
def on_right(e):
    close_menu()
    with open("cmd_trigger.txt", "w", encoding="utf-8") as f: f.write("WAKE")

root.bind("<Button-1>", on_down); root.bind("<B1-Motion>", on_move); root.bind("<ButtonRelease-1>", on_up); root.bind("<Button-3>", on_right); root.bind("<MouseWheel>", on_wheel)
hit_disc = c.create_oval(0, 0, 0, 0, fill="#020812", outline="#0a3959", width=1)
orbit_out = c.create_oval(0, 0, 0, 0, fill="", outline="#0e4d75", width=1, dash=(2, 6))
orbit_in = c.create_oval(0, 0, 0, 0, fill="", outline="#08324d", width=1, dash=(6, 4))
ticks = [c.create_line(0, 0, 0, 0, fill="#00aacc", width=1) for _ in range(36)]
shock1 = c.create_oval(0, 0, 0, 0, fill="", outline="#ffffff", width=3)
shock2 = c.create_oval(0, 0, 0, 0, fill="", outline="#00e5ff", width=2)
hud_a1 = c.create_arc(0, 0, 0, 0, start=0, extent=50, style="arc", outline="#00e5ff", width=2)
hud_a2 = c.create_arc(0, 0, 0, 0, start=180, extent=50, style="arc", outline="#00e5ff", width=2)
hud_b1 = c.create_arc(0, 0, 0, 0, start=90, extent=38, style="arc", outline="#80f7ff", width=2)
hud_b2 = c.create_arc(0, 0, 0, 0, start=270, extent=38, style="arc", outline="#80f7ff", width=2)
l_arc1 = c.create_arc(0, 0, 0, 0, start=0, extent=105, style="arc", outline="#ffab00", width=3, state="hidden")
l_arc2 = c.create_arc(0, 0, 0, 0, start=180, extent=105, style="arc", outline="#fff3cd", width=3, state="hidden")
pulse_r = c.create_oval(0, 0, 0, 0, fill="", outline="#ffab00", width=2, state="hidden")
halo_out = c.create_oval(0, 0, 0, 0, fill="#031929", outline="")
halo = c.create_oval(0, 0, 0, 0, fill="#062e4a", outline="")
kern = c.create_oval(0, 0, 0, 0, fill="#00e5ff", outline="#ffffff", width=2)
k_dot = c.create_oval(0, 0, 0, 0, fill="#ffffff", outline="")
ringe = [c.create_line(0, 0, 0, 0, fill="#00e5ff", width=2 if i % 4 == 0 else 1, smooth=True) for i in range(22)]
fx_parts = [[c.create_line(0, 0, 0, 0, fill="#80f7ff", width=2, capstyle="round"), (i / 28.0) * 6.2832, random.uniform(0.68, 0.96)] for i in range(28)]
amb_parts = [[c.create_oval(0, 0, 0, 0, fill="#80f7ff", outline=""), random.uniform(0, 6.2832), random.uniform(0.32, 0.88), random.uniform(0.4, 1.3) * random.choice([-1, 1]), random.uniform(1.2, 2.6), random.uniform(0, 6.28)] for _ in range(26)]

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
kurve, a_start, l_datei, modus, winkel, phase, anim_t = [], 0.0, "", "STANDBY", 0.0, "BOOT", 0.0

def lade_kurve(pfad):
    global kurve, a_start
    try:
        res = subprocess.run([FFMPEG, "-i", pfad, "-f", "s16le", "-ac", "1", "-ar", "8000", "-"], creationflags=0x08000000, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        kurve, a_start = [min(26.0, max(2.0, math.sqrt(sum(x * x for x in struct.unpack("<240h", res.stdout[p:p+480])) / 240.0) / 230.0)) for p in range(0, len(res.stdout) - 480, 480)], time.time()
    except:
        kurve = []

def loop():
    global modus, winkel, l_datei, kurve, phase, anim_t
    if os.path.exists("mainframe_active.flag"):
        root.destroy(); return
    if os.path.exists("hud_status.txt") and phase != "EXIT":
        try:
            with open("hud_status.txt", "r", encoding="utf-8") as f: raw = f.read().strip()
            if raw == "EXIT":
                close_menu(); phase, anim_t = "EXIT", 1.0
            elif raw.startswith("SIZE|"):
                val = raw.split("|", 1)[1]
                if val == "PLUS": set_size(SZ + 35)
                elif val == "MINUS": set_size(SZ - 35)
                elif val.isdigit(): set_size(int(val))
                os.remove("hud_status.txt")
            elif raw.startswith("POS|"):
                sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
                pos = {"RESET": (24, 24), "OL": (24, 24), "OR": (sw - SZ - 24, 24), "UL": (24, sh - SZ - 40), "UR": (sw - SZ - 24, sh - SZ - 40), "MITTE": (sw // 2 - SZ // 2, sh // 2 - SZ // 2), "LINKS": (24, sh // 2 - SZ // 2), "RECHTS": (sw - SZ - 24, sh // 2 - SZ // 2), "OBEN": (sw // 2 - SZ // 2, 24), "UNTEN": (sw // 2 - SZ // 2, sh - SZ - 40)}
                p = raw.split("|", 1)[1]
                if p in pos: root.geometry(f"{SZ}x{SZ}+{pos[p][0]}+{pos[p][1]}")
                os.remove("hud_status.txt")
            elif raw in ("HIDE", ""): modus, kurve, l_datei = "STANDBY", [], ""
            elif raw.startswith("SPEAK|"):
                _, pfad, _ = raw.split("|", 2); modus = "REDEN"
                if pfad != l_datei and os.path.exists(pfad):
                    l_datei = pfad; threading.Thread(target=lade_kurve, args=(pfad,), daemon=True).start()
            else: modus = "HOEREN" if "ich höre" in raw.lower() else "REDEN"
        except: pass

    cx, cy = SZ / 2.0, SZ / 2.0
    K = SZ / 216.0
    R_MAX = 104.0 * K

    c.coords(hit_disc, 12*K, 12*K, 204*K, 204*K)
    c.coords(orbit_out, 4*K, 4*K, 212*K, 212*K)
    c.coords(orbit_in, 18*K, 18*K, 198*K, 198*K)
    c.coords(hud_a1, 12*K, 12*K, 204*K, 204*K)
    c.coords(hud_a2, 12*K, 12*K, 204*K, 204*K)
    c.coords(hud_b1, 22*K, 22*K, 194*K, 194*K)
    c.coords(hud_b2, 22*K, 22*K, 194*K, 194*K)
    c.coords(l_arc1, 26*K, 26*K, 190*K, 190*K)
    c.coords(l_arc2, 26*K, 26*K, 190*K, 190*K)

    sc, twist = 1.0, 0.0
    if phase == "BOOT":
        anim_t = min(1.0, anim_t + 0.022)
        if anim_t < 0.35:
            p = anim_t / 0.35; sc = 0.05 + 0.15 * p; twist = (1.0 - p) * 5.0
            for ln, ang, r_rel in fx_parts:
                rad = r_rel * R_MAX
                d1 = rad * (1.0 - p**1.6); d2 = d1 + 14 * K * (1.0 - p); a = ang + p * 2.4
                c.coords(ln, cx + math.cos(a)*d1, cy + math.sin(a)*d1, cx + math.cos(a)*d2, cy + math.sin(a)*d2)
                c.itemconfig(ln, state="normal", fill="#ffffff" if p > 0.7 else "#00e5ff")
            c.itemconfig(shock1, state="hidden"); c.itemconfig(shock2, state="hidden")
        else:
            for ln, _, _ in fx_parts: c.itemconfig(ln, state="hidden")
            p = (anim_t - 0.35) / 0.65; e = 1.0 - (1.0 - p)**3; sc = 0.2 + 0.8 * e; twist = (1.0 - e) * 2.2
            sr1, sr2 = 102 * K * e, 76 * K * (p**1.3)
            c.itemconfig(shock1, state="normal" if p < 0.88 else "hidden", outline="#ffffff" if p < 0.35 else "#00e5ff", width=max(1, int(4*(1-p))))
            c.itemconfig(shock2, state="normal" if p < 0.92 else "hidden", outline="#80f7ff", width=max(1, int(2*(1-p))))
            c.coords(shock1, cx-sr1, cy-sr1, cx+sr1, cy+sr1); c.coords(shock2, cx-sr2, cy-sr2, cx+sr2, cy+sr2)
        if anim_t >= 1.0: phase = "NORMAL"; c.itemconfig(shock1, state="hidden"); c.itemconfig(shock2, state="hidden")
    elif phase == "EXIT":
        anim_t = max(0.0, anim_t - 0.025)
        if anim_t > 0.35:
            p = (anim_t - 0.35) / 0.65; sc = p**1.8; twist = (1.0 - p) * 6.5; sr1 = 98 * K * p
            c.itemconfig(shock1, state="normal", outline="#00e5ff", width=2); c.coords(shock1, cx-sr1, cy-sr1, cx+sr1, cy+sr1); c.itemconfig(shock2, state="hidden")
            for ln, _, _ in fx_parts: c.itemconfig(ln, state="hidden")
        else:
            p = 1.0 - (anim_t / 0.35); sc = max(0.01, (1.0 - p) * 0.12); sr1 = 104 * K * p
            c.itemconfig(shock1, state="normal", outline="#ffffff" if p < 0.5 else "#00e5ff", width=max(1, int(4*(1-p)))); c.coords(shock1, cx-sr1, cy-sr1, cx+sr1, cy+sr1)
            for ln, ang, r_rel in fx_parts:
                rad = r_rel * R_MAX; d1, d2, a = rad * p * 0.75, rad * p, ang - p * 1.8
                c.coords(ln, cx + math.cos(a)*d1, cy + math.sin(a)*d1, cx + math.cos(a)*d2, cy + math.sin(a)*d2); c.itemconfig(ln, state="normal", fill="#ffffff" if p < 0.4 else "#80f7ff")
        if anim_t <= 0.0: root.destroy(); return

    is_t = (os.path.exists("eingabe_active.flag") and phase == "NORMAL")
    is_h = (modus == "HOEREN" and phase == "NORMAL" and not is_t)
    for it in (l_arc1, l_arc2, pulse_r): c.itemconfig(it, state="normal" if (is_h or is_t) else "hidden")
    if is_t:
        farbe, hell, dunkel, dunkel2 = "#ff007f", "#ffcce6", "#290315", "#4d0527"
        c.itemconfig(hit_disc, fill="#17020c", outline="#660033"); c.itemconfig(orbit_out, outline="#800040"); c.itemconfig(orbit_in, outline="#59002b")
        c.itemconfig(l_arc1, outline="#ff007f"); c.itemconfig(l_arc2, outline="#ffcce6"); c.itemconfig(pulse_r, outline="#ff4da6")
    elif is_h:
        farbe, hell, dunkel, dunkel2 = "#ffab00", "#fff3cd", "#291b00", "#473000"
        c.itemconfig(hit_disc, fill="#140d00", outline="#593c00"); c.itemconfig(orbit_out, outline="#664400"); c.itemconfig(orbit_in, outline="#4d3300")
        c.itemconfig(l_arc1, outline="#ffab00"); c.itemconfig(l_arc2, outline="#fff3cd"); c.itemconfig(pulse_r, outline="#ffab00")
    else:
        farbe, hell, dunkel, dunkel2 = "#00e5ff", "#ccf9ff", "#031929", "#062e4a"
        c.itemconfig(hit_disc, fill="#020812", outline="#0a3959"); c.itemconfig(orbit_out, outline="#0e4d75"); c.itemconfig(orbit_in, outline="#08324d")

    winkel += (0.04 if modus == "STANDBY" and not is_t else (0.16 if (is_h or is_t) else 0.17)) + twist * 0.08
    c.itemconfig(hud_a1, start=(winkel*42)%360, outline=farbe); c.itemconfig(hud_a2, start=(winkel*42+180)%360, outline=farbe)
    c.itemconfig(hud_b1, start=(-winkel*68+90)%360, outline=hell); c.itemconfig(hud_b2, start=(-winkel*68+270)%360, outline=hell)
    for ti, tk_line in enumerate(ticks):
        ang = (ti / 36.0) * 6.2832 + winkel * 0.25; r_in, r_out = (89 if ti % 3 == 0 else 93) * K * sc, 98 * K * sc
        c.coords(tk_line, cx + r_in*math.cos(ang), cy + r_in*math.sin(ang), cx + r_out*math.cos(ang), cy + r_out*math.sin(ang))
        c.itemconfig(tk_line, fill=hell if ti % 9 == 0 else farbe)

    for p_item in amb_parts:
        pid, ang, r_rel, spd, sz_p, ph_p = p_item
        p_item[1] += spd * (0.015 if modus == "STANDBY" and not is_t else 0.038)
        rr = (r_rel * R_MAX + math.sin(winkel * 1.5 + ph_p) * 5.0 * K) * sc
        px, py = cx + math.cos(p_item[1]) * rr, cy + math.sin(p_item[1]) * rr
        pr_dot = max(0.8, sz_p * K * sc * (0.75 + 0.35 * math.sin(winkel * 3.0 + ph_p)))
        c.coords(pid, px - pr_dot, py - pr_dot, px + pr_dot, py + pr_dot)
        c.itemconfig(pid, fill="#ffffff" if math.sin(winkel * 3.0 + ph_p) > 0.65 else (hell if ph_p > 3.14 else farbe))

    idx = int((time.time() - a_start)/0.03)
    pegel = kurve[idx] if (modus == "REDEN" and kurve and 0 <= idx < len(kurve)) else (11.5 + 6.0 * math.sin(winkel * 3.8) if (is_h or is_t) else 2.5 + 1.4 * math.sin(winkel * 1.6))
    kp = min(12, int((pegel - 2.0) * 0.44))
    rk = max(1, (18 + kp) * K * sc)
    rh = max(1, (36 + kp) * K * sc)
    rho = max(1, (52 + kp) * K * sc)
    rd = max(1, (6 + kp // 2) * K * sc)
    basis_r = max(2, (56 + kp) * K * sc)

    if is_h or is_t:
        c.itemconfig(l_arc1, start=(winkel * 78) % 360)
        c.itemconfig(l_arc2, start=(-winkel * 78) % 360)
        pr = (26 + ((winkel * 25) % 66)) * K
        c.coords(pulse_r, cx - pr, cy - pr, cx + pr, cy + pr)

    c.coords(kern, cx - rk, cy - rk, cx + rk, cy + rk)
    c.coords(halo, cx - rh, cy - rh, cx + rh, cy + rh)
    c.coords(halo_out, cx - rho, cy - rho, cx + rho, cy + rho)
    c.coords(k_dot, cx - rd, cy - rd, cx + rd, cy + rd)
    c.itemconfig(kern, fill="#ffffff" if sc < 0.45 else (hell if pegel > 5 else farbe), outline=hell)
    c.itemconfig(halo, fill=dunkel2)
    c.itemconfig(halo_out, fill=dunkel)

    for idx_r, lin in enumerate(ringe):
        tilt = (idx_r / 22.0) * math.pi + (winkel * 0.68 if (is_h or is_t) else winkel * (0.35 if idx_r % 2 == 0 else -0.25)) + twist
        stauch = (0.28 + 0.48 * math.sin(winkel * 2.1 + idx_r)) if (is_h or is_t) else math.sin(winkel * 0.7 + idx_r * 0.3)
        pts_line = list()
        for s in range(25):
            a = (s / 24.0) * 6.2832
            r = basis_r + math.sin(a * 4 + winkel * 3 + idx_r) * (pegel * 0.45 * K * sc)
            x0, y0 = r * math.cos(a), r * math.sin(a) * stauch
            pts_line.extend([cx + x0 * math.cos(tilt) - y0 * math.sin(tilt), cy + x0 * math.sin(tilt) + y0 * math.cos(tilt)])
        c.coords(lin, *pts_line)
        c.itemconfig(lin, fill="#ffffff" if sc < 0.35 else (hell if idx_r % 4 == 0 else farbe))

    root.after(16, loop)

root.after(16, loop)
root.mainloop()
