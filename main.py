
import tkinter as tk
import ctypes
import random
import math

# ==========================================
# SETTINGS
# ==========================================

MAX_WINDOWS = 32

WINDOW_WIDTH = 260
WINDOW_HEIGHT = 120

UPDATE_SPEED = 25
MATRIX_SPEED = 45

GREEN = "#00ff41"
DARK_GREEN = "#008f11"
BLACK = "#000000"

# ==========================================
# WINDOWS API
# ==========================================

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32

SW_MINIMIZE = 6
SW_RESTORE = 9

ABM_GETSTATE = 4
ABM_SETSTATE = 10
ABS_AUTOHIDE = 1

own_pid = kernel32.GetCurrentProcessId()

# ==========================================
# STATE
# ==========================================

running = True

popups = []
popup_velocities = {}
popup_positions = {}

total_created = 0
total_closed = 0

minimised_windows = []
original_taskbar_state = None

# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("Matrix Background")
root.configure(bg=BLACK)

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

root.geometry(
    f"{screen_width}x{screen_height}+0+0"
)

root.overrideredirect(True)
root.attributes("-topmost", False)

# ==========================================
# MATRIX BACKGROUND
# ==========================================

canvas = tk.Canvas(
    root,
    bg=BLACK,
    highlightthickness=0
)

canvas.pack(fill="both", expand=True)

characters = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

font_size = 14
column_count = screen_width // font_size

columns = []

for i in range(column_count):
    columns.append({
        "x": i * font_size,
        "y": random.randint(-screen_height, 0),
        "speed": random.randint(3, 10),
        "length": random.randint(6, 20)
    })


def draw_matrix():

    if not running:
        return

    canvas.delete("matrix")

    for column in columns:

        x = column["x"]
        y = column["y"]

        for i in range(column["length"]):

            char_y = y - i * font_size

            if 0 <= char_y <= screen_height:

                character = random.choice(characters)

                if i == 0:
                    colour = "#ccffcc"
                elif i < 4:
                    colour = GREEN
                else:
                    colour = DARK_GREEN

                canvas.create_text(
                    x,
                    char_y,
                    text=character,
                    fill=colour,
                    font=("Consolas", font_size, "bold"),
                    tags="matrix"
                )

        column["y"] += column["speed"]

        if column["y"] - column["length"] * font_size > screen_height:
            column["y"] = random.randint(-300, 0)
            column["speed"] = random.randint(3, 10)
            column["length"] = random.randint(6, 20)

    root.after(MATRIX_SPEED, draw_matrix)


# ==========================================
# TASKBAR CONTROL
# ==========================================

class APPBARDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.c_ulong),
        ("hWnd", ctypes.c_void_p),
        ("uCallbackMessage", ctypes.c_uint),
        ("uEdge", ctypes.c_uint),
        ("rc", ctypes.c_long * 4),
        ("lParam", ctypes.c_long)
    ]


def get_taskbar_state():

    data = APPBARDATA()
    data.cbSize = ctypes.sizeof(data)

    return shell32.SHAppBarMessage(
        ABM_GETSTATE,
        ctypes.byref(data)
    )


def set_taskbar_state(state):

    data = APPBARDATA()
    data.cbSize = ctypes.sizeof(data)
    data.lParam = state

    shell32.SHAppBarMessage(
        ABM_SETSTATE,
        ctypes.byref(data)
    )


def hide_taskbar():

    global original_taskbar_state

    try:
        original_taskbar_state = get_taskbar_state()

        set_taskbar_state(
            original_taskbar_state | ABS_AUTOHIDE
        )

    except Exception as error:
        print("Taskbar error:", error)


def restore_taskbar():

    if original_taskbar_state is not None:
        set_taskbar_state(original_taskbar_state)


# ==========================================
# MINIMISE OTHER APPLICATIONS
# ==========================================

def minimise_other_apps():

    def callback(hwnd, extra):

        try:

            if not user32.IsWindowVisible(hwnd):
                return True

            process_id = ctypes.c_ulong()

            user32.GetWindowThreadProcessId(
                hwnd,
                ctypes.byref(process_id)
            )

            if process_id.value == own_pid:
                return True

            if user32.GetWindow(hwnd, 4):
                return True

            title_length = user32.GetWindowTextLengthW(hwnd)

            if title_length == 0:
                return True

            minimised_windows.append(hwnd)

            user32.ShowWindow(hwnd, SW_MINIMIZE)

        except Exception:
            pass

        return True

    callback_type = ctypes.WINFUNCTYPE(
        ctypes.c_bool,
        ctypes.c_void_p,
        ctypes.c_void_p
    )

    enum_callback = callback_type(callback)

    user32.EnumWindows(enum_callback, 0)


def restore_apps():

    for hwnd in minimised_windows:

        try:
            if user32.IsWindow(hwnd):
                user32.ShowWindow(hwnd, SW_RESTORE)

        except Exception:
            pass


# ==========================================
# SCOREBOARD
# ==========================================

scoreboard = tk.Toplevel(root)

scoreboard.overrideredirect(True)
scoreboard.geometry("+10+10")
scoreboard.attributes("-topmost", True)
scoreboard.configure(bg="#101010")

score_text = tk.Label(
    scoreboard,
    text="",
    fg=GREEN,
    bg="#101010",
    font=("Consolas", 11, "bold"),
    justify="left",
    padx=12,
    pady=10
)

score_text.pack()


def update_scoreboard():

    if not running:
        return

    score_text.config(
        text=(
            "MATRIX SYSTEM\n"
            "--------------------\n"
            f"Active windows: {len(popups)}\n"
            f"Total created: {total_created}\n"
            f"Total closed: {total_closed}\n"
            "--------------------\n"
            "Press ESC to stop"
        )
    )

    root.after(200, update_scoreboard)


# ==========================================
# POPUP WINDOWS
# ==========================================



def create_popup(start_x=None, start_y=None):

    global total_created

    if not running or len(popups) >= MAX_WINDOWS:
        return

    popup = tk.Toplevel(root)
    popup.title("CLOSE ME")
    popup.configure(bg="#111111")
    popup.attributes("-topmost", True)

    if start_x is None:
        start_x = random.randint(50, max(50, screen_width - WINDOW_WIDTH - 50))

    if start_y is None:
        start_y = random.randint(50, max(50, screen_height - WINDOW_HEIGHT - 50))

    start_x = max(0, min(int(start_x), screen_width - WINDOW_WIDTH))
    start_y = max(0, min(int(start_y), screen_height - WINDOW_HEIGHT))

    popup.geometry(
        f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{start_x}+{start_y}"
    )

    label = tk.Label(
        popup,
        text="CLOSE ME",
        bg="#111111",
        fg=GREEN,
        font=("Consolas", 20, "bold")
    )
    label.pack(expand=True)

    popup_velocities[popup] = [
        random.choice([-1, 1]) * random.randint(2, 7),
        random.choice([-1, 1]) * random.randint(2, 7)
    ]

    # Store the actual position ourselves.
    popup_positions[popup] = [start_x, start_y]

    popups.append(popup)
    total_created += 1

    popup.protocol(
        "WM_DELETE_WINDOW",
        lambda p=popup: close_popup(p)
    )

    popup.bind("<Escape>", lambda event: stop_everything())




def close_popup(popup):

    global total_closed

    if popup not in popups:
        return

    x, y = popup_positions[popup]

    popups.remove(popup)
    popup_velocities.pop(popup, None)
    popup_positions.pop(popup, None)

    try:
        popup.destroy()
    except Exception:
        pass

    total_closed += 1

    offset = WINDOW_WIDTH + 15

    create_popup(x - offset, y)
    create_popup(x + offset, y)


# ==========================================
# POPUP MOVEMENT
# ==========================================



def move_popups():

    if not running:
        return

    for popup in popups[:]:

        try:
            if not popup.winfo_exists():
                continue

            x, y = popup_positions[popup]
            dx, dy = popup_velocities[popup]

            x += dx
            y += dy

            max_x = screen_width - WINDOW_WIDTH
            max_y = screen_height - WINDOW_HEIGHT

            if x <= 0:
                x = 0
                dx = abs(dx)
            elif x >= max_x:
                x = max_x
                dx = -abs(dx)

            if y <= 0:
                y = 0
                dy = abs(dy)
            elif y >= max_y:
                y = max_y
                dy = -abs(dy)

            if random.random() < 0.025:
                dx = random.choice([-1, 1]) * random.randint(2, 7)

            if random.random() < 0.025:
                dy = random.choice([-1, 1]) * random.randint(2, 7)

            popup_positions[popup] = [x, y]
            popup_velocities[popup] = [dx, dy]

            popup.geometry(f"+{int(x)}+{int(y)}")

        except Exception:
            pass

    root.after(UPDATE_SPEED, move_popups)


# ==========================================
# EXIT
# ==========================================

def stop_everything(event=None):

    global running

    if not running:
        return

    running = False

    for popup in popups[:]:

        try:
            popup.destroy()
        except Exception:
            pass

    popups.clear()
    popup_velocities.clear()

    restore_taskbar()
    restore_apps()

    try:
        root.destroy()
    except Exception:
        pass


# ==========================================
# START
# ==========================================

root.bind_all("<Escape>", stop_everything)

minimise_other_apps()
hide_taskbar()

create_popup()

draw_matrix()
move_popups()
update_scoreboard()

root.mainloop()

if running:
    restore_taskbar()
    restore_apps()

#aweosme btw