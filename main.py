import tkinter as tk
import random
import signal
import colorsys
import ctypes
import urllib.request
import json
import threading
import math

# --- 1. DUAL-MONITOR DIMENSIONS ---
user32 = ctypes.windll.user32
VIRT_X = user32.GetSystemMetrics(76)
VIRT_Y = user32.GetSystemMetrics(77)
VIRT_W = user32.GetSystemMetrics(78)
VIRT_H = user32.GetSystemMetrics(79)

# --- 2. LAUNCHER WINDOW ("CLICK HERE") ---
app = tk.Tk()
app.title("Totally Normal App")
app.geometry("360x200+50+50")
app.configure(bg="#11111b")
app.attributes("-topmost", True)

status_label = tk.Label(
    app,
    text="Ready when you are...",
    fg="#cdd6f4",
    bg="#11111b",
    font=("Arial", 12)
)
status_label.pack(pady=(25, 10))

# --- 3. SAFETY KILL SWITCH (Ctrl + C) ---
def kill_all(event=None):
    print("Killed safely!")
    app.destroy()

app.bind_all("<Control-c>", kill_all)
app.bind_all("<Control-C>", kill_all)
signal.signal(signal.SIGINT, lambda sig, frame: app.destroy())

# --- 4. BATCH JOKE POOL ---
joke_pool = []

def refill_joke_pool():
    try:
        url = "https://jokeapi.dev"
        req = urllib.request.Request(url, headers={"User-Agent": "PythonJokePopups/1.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
            for item in data.get("jokes", []):
                if item.get("type") == "single":
                    joke_pool.append(item["joke"])
                else:
                    joke_pool.append(f"{item['setup']}\n\n{item['delivery']}")
    except Exception:
        joke_pool.extend([
            "Why do programmers prefer dark mode?\nBecause light attracts bugs!",
            "Why did the developer go broke?\nBecause he used up all his cache.",
            "How many programmers does it take to change a light bulb?\nNone, that's a hardware problem.",
            "What's a pirate's favorite programming language?\nR! (Actually it's C.)"
        ])

def assign_joke(canvas, text_id):
    if len(joke_pool) < 5:
        refill_joke_pool()
    joke_text = joke_pool.pop(0) if joke_pool else "No joke loaded!"
    if canvas.winfo_exists():
        canvas.after(0, lambda: canvas.itemconfigure(text_id, text=joke_text))

threading.Thread(target=refill_joke_pool, daemon=True).start()

# --- 5. SHAPE & EMOJI SETUP ---
INVISIBLE_KEY = "#010101"
SHAPES = ["circle", "star", "heart", "hexagon", "diamond"]
EMOJIS = ["😂", "🔥", "💀", "✨", "🚀", "🤡", "⚡", "🎉", "👾", "🌈"]

def get_shape_points(shape, size, pad=34):
    cx, cy = size / 2, size / 2
    r = (size / 2) - pad

    if shape == "star":
        pts = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            curr_r = r if i % 2 == 0 else r * 0.48
            pts.extend([cx + curr_r * math.cos(angle), cy + curr_r * math.sin(angle)])
        return pts

    elif shape == "hexagon":
        pts = []
        for i in range(6):
            angle = math.radians(i * 60)
            pts.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
        return pts

    elif shape == "diamond":
        return [cx, cy - r, cx + r, cy, cx, cy + r, cx - r, cy]

    elif shape == "heart":
        pts = []
        scale = r / 17
        for deg in range(0, 360, 10):
            t = math.radians(deg)
            hx = 16 * (math.sin(t) ** 3)
            hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.extend([cx + hx * scale, cy + hy * scale])
        return pts

    return []

# --- 6. SPAWNER & ANIMATION ---
count = 0
MAX_WINDOWS = 45
SPAWN_SPEED_MS = 25
spawned_windows = []  # [win, canvas, shape_id, text_id, emoji_ids, shape_type, hue, cx, cy, base_size, phase, spin_angle]
is_running = False

def hue_to_hex(h):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, 0.90, 1.0)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

def spawn_window():
    global count
    if count < MAX_WINDOWS:
        count += 1

        new_win = tk.Toplevel(app)
        new_win.overrideredirect(True)
        new_win.attributes("-topmost", True)
        new_win.configure(bg=INVISIBLE_KEY)
        new_win.wm_attributes("-transparentcolor", INVISIBLE_KEY)

        base_size = random.randint(310, 410)
        cx = random.randint(VIRT_X + 230, max(VIRT_X + 230, VIRT_X + VIRT_W - 230))
        cy = random.randint(VIRT_Y + 230, max(VIRT_Y + 230, VIRT_Y + VIRT_H - 230))
        new_win.geometry(f"{base_size}x{base_size}+{cx - base_size//2}+{cy - base_size//2}")

        start_hue = (count * 0.05) % 1.0
        fill_color = hue_to_hex(start_hue)
        border_color = hue_to_hex(start_hue + 0.5)  # Opposite side of the rainbow wheel!
        shape_type = random.choice(SHAPES)

        canvas = tk.Canvas(new_win, width=base_size, height=base_size, bg=INVISIBLE_KEY, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        # Rainbow fill + contrasting rainbow border (width=9)
        if shape_type == "circle":
            shape_id = canvas.create_oval(
                34, 34, base_size - 34, base_size - 34,
                fill=fill_color, outline=border_color, width=9
            )
        else:
            shape_id = canvas.create_polygon(
                get_shape_points(shape_type, base_size),
                fill=fill_color, outline=border_color, width=9,
                smooth=(shape_type == "heart"), joinstyle="round"
            )

        # Dark bold text so jokes stay easy to read on bright rainbow backgrounds
        text_id = canvas.create_text(
            base_size / 2,
            base_size / 2,
            text="Loading...",
            fill="#11111b",
            font=("Arial", 10, "bold"),
            width=base_size * 0.45,
            justify="center"
        )

        # 3 spinning emojis
        chosen_emojis = random.sample(EMOJIS, 3)
        emoji_ids = [
            canvas.create_text(0, 0, text=e, font=("Segoe UI Emoji", 18))
            for e in chosen_emojis
        ]

        pulse_phase = count * 0.4
        spin_angle = random.uniform(0, 360)
        spawned_windows.append([
            new_win, canvas, shape_id, text_id, emoji_ids,
            shape_type, start_hue, cx, cy, base_size, pulse_phase, spin_angle
        ])
        threading.Thread(target=assign_joke, args=(canvas, text_id), daemon=True).start()

        app.after(SPAWN_SPEED_MS, spawn_window)

def animate_windows():
    for item in spawned_windows:
        win, canvas, shape_id, text_id, emoji_ids, shape_type, current_hue, cx, cy, base_size, phase, spin_angle = item
        if win.winfo_exists():
            # 1. Shift BOTH the rainbow fill AND the contrasting rainbow border
            new_hue = (current_hue + 0.025) % 1.0
            item[6] = new_hue
            canvas.itemconfigure(
                shape_id,
                fill=hue_to_hex(new_hue),
                outline=hue_to_hex(new_hue + 0.5)
            )

            # 2. Pulsate size
            new_phase = phase + 0.20
            item[10] = new_phase
            size = int(base_size + (math.sin(new_phase) * 45))

            x = cx - (size // 2)
            y = cy - (size // 2)
            win.geometry(f"{size}x{size}+{x}+{y}")

            if shape_type == "circle":
                canvas.coords(shape_id, 34, 34, size - 34, size - 34)
            else:
                canvas.coords(shape_id, *get_shape_points(shape_type, size))

            canvas.coords(text_id, size / 2, size / 2)
            canvas.itemconfigure(text_id, width=size * 0.45)

            # 3. Spin the 3 emojis around the outside
            new_angle = (spin_angle + 6) % 360
            item[11] = new_angle
            orbit_r = (size / 2) - 18
            for idx, eid in enumerate(emoji_ids):
                rad = math.radians(new_angle + (idx * 120))
                ex = (size / 2) + orbit_r * math.cos(rad)
                ey = (size / 2) + orbit_r * math.sin(rad)
                canvas.coords(eid, ex, ey)

    app.after(30, animate_windows)

# --- 7. BUTTON TRIGGER FUNCTION ---
def start_chaos():
    global is_running
    if not is_running:
        is_running = True
        status_label.configure(text="Press Ctrl + C to stop!", fg="#f38ba8")
        trigger_btn.configure(text="RUNNING...", bg="#f38ba8", state="disabled")
        spawn_window()
        animate_windows()

trigger_btn = tk.Button(
    app,
    text="CLICK HERE",
    command=start_chaos,
    bg="#a6e3a1",
    fg="#11111b",
    activebackground="#94e2d5",
    font=("Arial", 16, "bold"),
    padx=25,
    pady=10,
    borderwidth=0,
    cursor="hand2"
)
trigger_btn.pack(pady=10)

app.mainloop()
