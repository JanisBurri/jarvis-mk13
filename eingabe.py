import tkinter as tk, os, sys, math, random, atexit

os.chdir(os.path.dirname(os.path.abspath(__file__)))
with open("eingabe_active.flag", "w") as f:
    f.write("1")

def cleanup():
    try:
        os.remove("eingabe_active.flag")
    except:
        pass

atexit.register(cleanup)

T = "#010203"
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", T)
root.attributes("-alpha", 0.96)

sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{sw}x{sh}+0+0")
root.configure(bg=T)

c = tk.Canvas(root, width=sw, height=sh, bg=T, highlightthickness=0)
c.pack(fill="both", expand=True)

bx = int(sys.argv[1]) if len(sys.argv) > 1 else 132
by = int(sys.argv[2]) if len(sys.argv) > 2 else 132
mx, my = sw // 2, sh // 2
W, H = 530, 114

ctrl_x = (bx + mx) / 2 + (by - my) * 0.25
ctrl_y = min(by, my) - max(120, abs(mx - bx) * 0.28)

def bogen_pt(u):
    x = (1 - u) ** 2 * bx + 2 * (1 - u) * u * ctrl_x + u ** 2 * mx
    y = (1 - u) ** 2 * by + 2 * (1 - u) * u * ctrl_y + u ** 2 * my
    return x, y

trail_glow = c.create_line(bx, by, bx, by, fill="#59002b", width=11, capstyle="round", smooth=True)
trail_mid = c.create_line(bx, by, bx, by, fill="#ff007f", width=5, capstyle="round", smooth=True)
trail_core = c.create_line(bx, by, bx, by, fill="#ffe6f2", width=2, capstyle="round", smooth=True)
star_halo = c.create_oval(bx - 13, by - 13, bx + 13, by + 13, fill="#ff007f", outline="")
star_head = c.create_oval(bx - 6, by - 6, bx + 6, by + 6, fill="#ffffff", outline="")
dust = list()

shock1 = c.create_oval(mx, my, mx, my, fill="", outline="#ffffff", width=3, state="hidden")
shock2 = c.create_oval(mx, my, mx, my, fill="", outline="#ff007f", width=2, state="hidden")

sparks = list()
for i in range(28):
    ang = (i / 28.0) * 6.2832 + random.uniform(-0.12, 0.12)
    spd = random.uniform(45, 135)
    col = random.choice(["#ffffff", "#ffe6f2", "#ff66b2", "#ff007f"])
    sp = c.create_line(mx, my, mx, my, fill=col, width=2 if i % 2 == 0 else 1, capstyle="round", state="hidden")
    sparks.append([sp, ang, spd])

box_glow = c.create_polygon(0, 0, 0, 0, fill="", outline="#4d0026", width=6, state="hidden")
box_out = c.create_polygon(0, 0, 0, 0, fill="#12020a", outline="#ff007f", width=2, state="hidden")
box_in = c.create_polygon(0, 0, 0, 0, fill="", outline="#6b0036", width=1, state="hidden")
inp_box = c.create_rectangle(mx - W // 2 + 24, my - H // 2 + 48, mx + W // 2 - 104, my - H // 2 + 96, fill="#1f0311", outline="#ff3399", width=1, state="hidden")
scan_line = c.create_line(0, 0, 0, 0, fill="#ffffff", width=2, state="hidden")
corners = [c.create_line(0, 0, 0, 0, fill="#ff80bf", width=2, state="hidden") for _ in range(5)]

lbl_t = c.create_text(mx - W // 2 + 24, my - H // 2 + 20, text="◈ J.A.R.V.I.S. // NEURAL DIRECT-LINK", fill="#ff4da6", font=("Consolas", 9, "bold"), anchor="w", state="hidden")
lbl_s = c.create_text(mx + W // 2 - 48, my - H // 2 + 20, text="● BERINGEN-NODE", fill="#ff80bf", font=("Consolas", 8), anchor="e", state="hidden")
btn_c = c.create_text(mx + W // 2 - 22, my - H // 2 + 20, text="✕", fill="#ffffff", font=("Consolas", 10, "bold"), anchor="e", state="hidden")

ent = tk.Entry(root, bg="#1f0311", fg="#ffe6f2", insertbackground="#ff4da6", font=("Consolas", 11), relief="flat", bd=0)
btn_s = tk.Button(root, text="SENDEN ➤", bg="#59002b", fg="#ffe6f2", activebackground="#ff007f", activeforeground="#ffffff", font=("Consolas", 9, "bold"), relief="flat", bd=0, cursor="hand2")
btn_s.bind("<Enter>", lambda e: btn_s.config(bg="#ff007f", fg="#ffffff"))
btn_s.bind("<Leave>", lambda e: btn_s.config(bg="#59002b", fg="#ffe6f2"))
phase, t, scan_ang = "SHOOT", 0.0, 0.0

def poly_pts(cx, cy, w, h, cut):
    x1, y1, x2, y2 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    return [x1 + cut, y1, x2 - cut, y1, x2, y1 + cut, x2, y2 - cut, x2 - cut, y2, x1 + cut, y2, x1, y2 - cut, x1, y1 + cut]

def show_frame(visible):
    st = "normal" if visible else "hidden"
    for it in (box_glow, box_out, box_in):
        c.itemconfig(it, state=st)

def place_corners():
    x1, y1, x2, y2 = mx - W // 2, my - H // 2, mx + W // 2, my + H // 2
    c.coords(corners[0], x1, y1 + 22, x1, y1 + 14, x1 + 14, y1, x1 + 22, y1)
    c.coords(corners[1], x2 - 22, y1, x2 - 16, y1, x2, y1 + 14, x2, y1 + 22)
    c.coords(corners[2], x1, y2 - 22, x1, y2 - 14, x1 + 14, y2, x1 + 22, y2)
    c.coords(corners[3], x2 - 22, y2, x2 - 16, y2, x2, y2 - 14, x2, y2 - 22)
    c.coords(corners[4], x1 + 24, y1 + 32, x2 - 24, y1 + 32)
    for k in range(5):
        c.itemconfig(corners[k], state="normal")

def senden(e=None):
    txt = ent.get().strip()
    if txt:
        with open("cmd_trigger.txt", "w", encoding="utf-8") as f:
            f.write("TEXT|" + txt)
    schliessen()

def schliessen(e=None):
    global phase, t
    if phase != "CLOSE":
        cleanup()
        ent.place_forget()
        btn_s.place_forget()
        for it in [lbl_t, lbl_s, btn_c, inp_box, scan_line] + corners:
            c.itemconfig(it, state="hidden")
        phase, t = "CLOSE", 1.0

btn_s.config(command=senden)
c.tag_bind(btn_c, "<Button-1>", schliessen)
ent.bind("<Return>", senden)
ent.bind("<KP_Enter>", senden)
root.bind("<Escape>", schliessen)

def anim():
    global phase, t, scan_ang
    for d in dust[:]:
        d[1] += d[3]
        d[2] += d[4]
        d[5] -= 1
        if d[5] <= 0:
            c.delete(d[0])
            dust.remove(d)
        else:
            c.coords(d[0], d[1] - 1.5, d[2] - 1.5, d[1] + 1.5, d[2] + 1.5)

    if phase == "SHOOT":
        t = min(1.0, t + 0.055)
        e = 1.0 - (1.0 - t) ** 2.2
        tail_start = max(0.0, e - 0.45)
        pts = list()
        for s in range(18):
            u = tail_start + (e - tail_start) * (s / 17.0)
            pts.extend(bogen_pt(u))
        c.coords(trail_glow, *pts)
        c.coords(trail_mid, *pts)
        c.coords(trail_core, *pts)
        hx, hy = bogen_pt(e)
        c.coords(star_halo, hx - 13, hy - 13, hx + 13, hy + 13)
        c.coords(star_head, hx - 6, hy - 6, hx + 6, hy + 6)
        dot = c.create_oval(hx, hy, hx + 3, hy + 3, fill="#ff80bf", outline="")
        dust.append([dot, hx, hy, random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5), 14])
        if t >= 1.0:
            phase, t = "BOOM", 0.0
            for it in (trail_glow, trail_mid, trail_core, star_halo, star_head):
                c.itemconfig(it, state="hidden")
            c.itemconfig(shock1, state="normal")
            c.itemconfig(shock2, state="normal")
            for sp, _, _ in sparks:
                c.itemconfig(sp, state="normal")
            show_frame(True)

    elif phase == "BOOM":
        t = min(1.0, t + 0.065)
        e = 1.0 - (1.0 - t) ** 2.5
        r1, r2 = int(110 * e), int(72 * e)
        c.coords(shock1, mx - r1, my - r1, mx + r1, my + r1)
        c.coords(shock2, mx - r2, my - r2, mx + r2, my + r2)
        c.itemconfig(shock1, outline="#ffffff" if t < 0.4 else "#ff4da6", width=max(1, int(4 * (1 - t))))
        c.itemconfig(shock2, outline="#ff007f" if t < 0.6 else "#5c002e", width=max(1, int(3 * (1 - t))))
        for sp, ang, spd in sparks:
            d1, d2 = spd * e * 0.6, spd * e
            c.coords(sp, mx + math.cos(ang) * d1, my + math.sin(ang) * d1, mx + math.cos(ang) * d2, my + math.sin(ang) * d2)
        cw, ch = max(20, int(W * e)), max(6, int(H * e))
        cut = max(2, int(16 * e))
        c.coords(box_glow, *poly_pts(mx, my, cw + 6, ch + 6, cut + 2))
        c.coords(box_out, *poly_pts(mx, my, cw, ch, cut))
        c.coords(box_in, *poly_pts(mx, my, max(12, cw - 10), max(4, ch - 10), max(1, cut - 2)))
        if t >= 1.0:
            phase = "READY"
            c.itemconfig(shock1, state="hidden")
            c.itemconfig(shock2, state="hidden")
            for sp, _, _ in sparks:
                c.itemconfig(sp, state="hidden")
            place_corners()
            for it in (lbl_t, lbl_s, btn_c, inp_box, scan_line):
                c.itemconfig(it, state="normal")
            ent.place(x=mx - W // 2 + 28, y=my - H // 2 + 46, width=W - 132, height=36)
            btn_s.place(x=mx + W // 2 - 92, y=my - H // 2 + 42, width=70, height=44)
            root.lift()
            root.focus_force()
            ent.focus_set()

    elif phase == "READY":
        scan_ang += 0.075
        sx = mx + math.sin(scan_ang) * (W // 2 - 68)
        c.coords(scan_line, sx - 38, my - H // 2 + 32, sx + 38, my - H // 2 + 32)

    elif phase == "CLOSE":
        t = max(0.0, t - 0.1)
        e = t ** 2
        if e <= 0.02:
            cleanup()
            root.destroy()
            return
        cw, ch = max(16, int(W * e)), max(4, int(H * e))
        cut = max(2, int(16 * e))
        c.coords(box_glow, *poly_pts(mx, my, cw + 6, ch + 6, cut + 2))
        c.coords(box_out, *poly_pts(mx, my, cw, ch, cut))
        c.coords(box_in, *poly_pts(mx, my, max(10, cw - 10), max(2, ch - 10), max(1, cut - 2)))

    root.after(16, anim)

root.after(16, anim)
root.mainloop()
