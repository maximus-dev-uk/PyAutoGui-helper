
import tkinter as tk
import random
import colorsys
import math

# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

MAX_WINDOWS = 100
SPAWN_SPEED_MS = 1
ANIMATION_SPEED_MS = 10

WINDOW_SIZE = 300
GRID_SPACING = 220

SHAPES = ["star", "heart", "hexagon", "diamond"]

INVISIBLE_KEY = "#010101"

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the computer go to the doctor? It had a virus!",
    "Why did the developer go broke? He used up all his cache!",
    "There are 10 types of people: those who understand binary and those who don't.",
    "Why was the computer cold? It left its Windows open!",
    "Why do Java developers wear glasses? Because they don't C#!",
    "What is a computer's favourite snack? Microchips!",
    "Why did the keyboard break up with the mouse? It felt clicked!",
    "Why did the computer sneeze? It had a bad connection!",
    "Why was the computer tired? It had too many tabs open!"
]

root = tk.Tk()
root.title("Totally Normal App")
root.geometry("360x210+50+50")
root.configure(bg="#11111b")
root.attributes("-topmost", True)

SCREEN_W = root.winfo_screenwidth()
SCREEN_H = root.winfo_screenheight()

WINDOWS = []
window_count = 0
running = False

# --------------------------------------------------
# 2. SCREEN GRID
# --------------------------------------------------

grid_positions = []

columns = math.ceil(SCREEN_W / GRID_SPACING)
rows = math.ceil(SCREEN_H / GRID_SPACING)

for row in range(rows):
    for col in range(columns):
        centre_x = min(
            col * GRID_SPACING + GRID_SPACING // 2,
            SCREEN_W
        )

        centre_y = min(
            row * GRID_SPACING + GRID_SPACING // 2,
            SCREEN_H
        )

        grid_positions.append((centre_x, centre_y))

random.shuffle(grid_positions)

# --------------------------------------------------
# 3. COLOURS
# --------------------------------------------------

def hue_to_hex(hue):
    r, g, b = colorsys.hsv_to_rgb(
        hue % 1,
        0.95,
        1
    )

    return (
        f"#{int(r * 255):02x}"
        f"{int(g * 255):02x}"
        f"{int(b * 255):02x}"
    )

# --------------------------------------------------
# 4. SHAPE POINTS
# --------------------------------------------------

def get_points(shape, size, angle):
    cx = size / 2
    cy = size / 2

    radius = size / 2 - 12

    points = []

    if shape == "star":
        for i in range(10):
            a = math.radians(i * 36 - 90)
            r = radius if i % 2 == 0 else radius * 0.45

            points.extend([
                cx + r * math.cos(a),
                cy + r * math.sin(a)
            ])

    elif shape == "hexagon":
        for i in range(6):
            a = math.radians(i * 60 - 30)

            points.extend([
                cx + radius * math.cos(a),
                cy + radius * math.sin(a)
            ])

    elif shape == "diamond":
        points = [
            cx, cy - radius,
            cx + radius, cy,
            cx, cy + radius,
            cx - radius, cy
        ]

    elif shape == "heart":
        scale = radius / 17

        for degree in range(0, 360, 8):
            t = math.radians(degree)

            hx = 16 * math.sin(t) ** 3

            hy = -(
                13 * math.cos(t)
                - 5 * math.cos(2 * t)
                - 2 * math.cos(3 * t)
                - math.cos(4 * t)
            )

            points.extend([
                cx + hx * scale,
                cy + hy * scale
            ])

    # Rotate every point around the centre.
    rotation = math.radians(angle)

    rotated = []

    for i in range(0, len(points), 2):
        px = points[i] - cx
        py = points[i + 1] - cy

        rx = px * math.cos(rotation) - py * math.sin(rotation)
        ry = px * math.sin(rotation) + py * math.cos(rotation)

        rotated.extend([
            cx + rx,
            cy + ry
        ])

    return rotated

# --------------------------------------------------
# 5. CREATE POP-UP
# --------------------------------------------------

def spawn_window():
    global window_count

    if not running or window_count >= MAX_WINDOWS:
        return

    window_count += 1

    size = WINDOW_SIZE

    # Cycle through the entire screen grid.
    position_index = (window_count - 1) % len(grid_positions)

    cx, cy = grid_positions[position_index]

    # Add a little random variation.
    cx += random.randint(-35, 35)
    cy += random.randint(-35, 35)

    # Allow the window to extend slightly beyond the edge
    # so the actual shape can reach the screen boundary.
    x = cx - size // 2
    y = cy - size // 2

    shape = random.choice(SHAPES)
    hue = random.random()

    popup = tk.Toplevel(root)
    popup.overrideredirect(True)
    popup.attributes("-topmost", True)

    popup.configure(bg=INVISIBLE_KEY)

    popup.wm_attributes(
        "-transparentcolor",
        INVISIBLE_KEY
    )

    popup.geometry(
        f"{size}x{size}+{x}+{y}"
    )

    canvas = tk.Canvas(
        popup,
        width=size,
        height=size,
        bg=INVISIBLE_KEY,
        highlightthickness=0
    )

    canvas.pack(fill="both", expand=True)

    shape_id = canvas.create_polygon(
        get_points(shape, size, 0),
        fill=hue_to_hex(hue),
        outline=hue_to_hex(hue + 0.5),
        width=8,
        smooth=(shape == "heart"),
        joinstyle="round"
    )

    joke = random.choice(JOKES)

    text_id = canvas.create_text(
        size / 2,
        size / 2,
        text=joke,
        fill="#11111b",
        font=("Arial", 11, "bold"),
        width=size * 0.55,
        justify="center"
    )

    WINDOWS.append({
        "window": popup,
        "canvas": canvas,
        "shape_id": shape_id,
        "text_id": text_id,
        "shape": shape,
        "size": size,
        "hue": hue,
        "angle": random.randint(0, 360),
        "phase": random.random() * 6,
        "x": x,
        "y": y
    })

    root.after(SPAWN_SPEED_MS, spawn_window)

# --------------------------------------------------
# 6. ANIMATION
# --------------------------------------------------

def animate_windows():
    if not running:
        return

    for item in WINDOWS:
        try:
            popup = item["window"]
            canvas = item["canvas"]

            if not popup.winfo_exists():
                continue

            # Rotate faster.
            item["angle"] += 7

            # Rainbow colour changes.
            item["hue"] += 0.008

            # Pulsating animation.
            item["phase"] += 0.13

            size = int(
                item["size"] +
                math.sin(item["phase"]) * 12
            )

            # Update window position and size.
            popup.geometry(
                f"{size}x{size}+{item['x']}+{item['y']}"
            )

            canvas.configure(
                width=size,
                height=size
            )

            # Rotate the actual shape.
            canvas.coords(
                item["shape_id"],
                *get_points(
                    item["shape"],
                    size,
                    item["angle"]
                )
            )

            # Change its rainbow colours.
            canvas.itemconfigure(
                item["shape_id"],
                fill=hue_to_hex(item["hue"]),
                outline=hue_to_hex(item["hue"] + 0.5)
            )

            # Keep the joke centred.
            canvas.coords(
                item["text_id"],
                size / 2,
                size / 2
            )

            canvas.itemconfigure(
                item["text_id"],
                width=size * 0.55
            )

        except tk.TclError:
            continue

    root.after(
        ANIMATION_SPEED_MS,
        animate_windows
    )

# --------------------------------------------------
# 7. STOP EVERYTHING
# --------------------------------------------------

def stop_everything(event=None):
    global running

    running = False

    for item in WINDOWS:
        try:
            item["window"].destroy()
        except tk.TclError:
            pass

    WINDOWS.clear()

    try:
        root.destroy()
    except tk.TclError:
        pass

# --------------------------------------------------
# 8. START BUTTON
# --------------------------------------------------

def start_chaos():
    global running

    if running:
        return

    running = True

    status_label.configure(
        text="RUNNING! Press ESC to stop.",
        fg="#f38ba8"
    )

    start_button.configure(
        text="RUNNING...",
        state="disabled"
    )

    spawn_window()
    animate_windows()

# --------------------------------------------------
# 9. LAUNCHER
# --------------------------------------------------

status_label = tk.Label(
    root,
    text="Ready when you are...",
    fg="#cdd6f4",
    bg="#11111b",
    font=("Arial", 12)
)

status_label.pack(pady=(20, 10))

start_button = tk.Button(
    root,
    text="CLICK HERE",
    command=start_chaos,
    bg="#a6e3a1",
    fg="#11111b",
    font=("Arial", 16, "bold"),
    padx=25,
    pady=10,
    borderwidth=0
)

start_button.pack(pady=5)

stop_button = tk.Button(
    root,
    text="STOP EVERYTHING",
    command=stop_everything,
    bg="#f38ba8",
    fg="#11111b",
    font=("Arial", 10, "bold"),
    borderwidth=0
)

stop_button.pack(pady=5)

# Emergency keyboard controls.
root.bind_all("<Escape>", stop_everything)
root.bind_all("<Control-c>", stop_everything)
root.bind_all("<Control-C>", stop_everything)

root.protocol(
    "WM_DELETE_WINDOW",
    stop_everything
)

root.mainloop()
