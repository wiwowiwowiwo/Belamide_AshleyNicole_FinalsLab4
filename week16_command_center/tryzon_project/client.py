import os
import tkinter as tk

import requests

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageTk
except ImportError:
    Image = None  # Pillow is not installed: everything falls back to flat colors

API_URL = "http://127.0.0.1:8000/api/status/"
REFRESH_MS = 10000  # auto-refresh every 10 seconds
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Emerald, cream and gold theme
EMERALD = "#0F3D34"
EMERALD_LIGHT = "#134E43"
CREAM = "#F7F6F1"
GOLD = "#C8A96A"
GOLD_RGB = (200, 169, 106, 255)
MIST = "#E6F0E9"
MUTED = "#A9C4BA"
NOTICE_BG = "#F1ECDC"

SERIF = "Georgia"
SANS = "Segoe UI"

root = tk.Tk()
root.title("TryzonGuild Remote Command Center")
root.geometry("600x580")
root.configure(bg=CREAM)
root.resizable(False, False)

try:
    root.iconbitmap(os.path.join(BASE_DIR, "logo.ico"))
except tk.TclError:
    pass  # no icon file, or not Windows: keep the default icon


# ---------- Image helpers (all need Pillow) ----------
def load_logo(filename="logo.png", size=72):
    if Image is None:
        return None
    path = os.path.join(BASE_DIR, filename)
    try:
        img = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
        img.putalpha(mask)
        return ImageTk.PhotoImage(img)
    except (FileNotFoundError, OSError):
        return None


def silk_image(width, height):
    """A soft, silk-like emerald picture: glow on the left, darker on the right."""
    glow = Image.new("RGB", (width, height), EMERALD)
    d = ImageDraw.Draw(glow)
    d.ellipse((-width * 0.10, -height * 1.6, width * 0.45, height * 1.2), fill="#25705D")
    d.ellipse((width * 0.15, height * 0.2, width * 0.65, height * 2.2), fill="#1B5B4C")
    d.ellipse((width * 0.62, -height * 0.9, width * 1.15, height * 1.5), fill="#0A2C25")
    glow = glow.filter(ImageFilter.GaussianBlur(height * 0.6))

    light = Image.new("L", (width, height), 0)
    ImageDraw.Draw(light).polygon(
        [(width * 0.38, 0), (width * 0.50, 0), (width * 0.36, height), (width * 0.24, height)], fill=45)
    light = light.filter(ImageFilter.GaussianBlur(height * 0.22))

    dark = Image.new("L", (width, height), 0)
    ImageDraw.Draw(dark).polygon(
        [(width * 0.68, 0), (width * 0.86, 0), (width * 0.72, height), (width * 0.54, height)], fill=80)
    dark = dark.filter(ImageFilter.GaussianBlur(height * 0.22))

    glow.paste((255, 255, 255), (0, 0), light.point(lambda v: v // 2))
    glow.paste((0, 0, 0), (0, 0), dark.point(lambda v: v // 2))
    return glow


def make_silk(width, height):
    if Image is None:
        return None
    return ImageTk.PhotoImage(silk_image(width, height))


def make_card(width, height, radius=10):
    """Silk picture with rounded corners and a thin gold border."""
    if Image is None:
        return None
    s = 3  # draw big, then shrink, so the corners look smooth
    outer = Image.new("L", (width * s, height * s), 0)
    ImageDraw.Draw(outer).rounded_rectangle(
        (0, 0, width * s - 1, height * s - 1), radius * s, fill=255)
    inner = Image.new("L", (width * s, height * s), 0)
    ImageDraw.Draw(inner).rounded_rectangle(
        (s, s, width * s - 1 - s, height * s - 1 - s), radius * s, fill=255)
    outer = outer.resize((width, height), Image.LANCZOS)
    ring = ImageChops.subtract(outer, inner.resize((width, height), Image.LANCZOS))

    card = silk_image(width, height).convert("RGBA")
    card.paste(GOLD_RGB, (0, 0), ring)
    card.putalpha(outer)
    return ImageTk.PhotoImage(card)


# ---------- Header ----------
header = tk.Canvas(root, width=600, height=96, bg=EMERALD, highlightthickness=0)
header.pack(fill="x")

silk_header = make_silk(600, 96)  # keep these variables, or Tkinter drops the images
if silk_header:
    header.create_image(0, 0, image=silk_header, anchor="nw")

logo_img = load_logo("logo.png")
if logo_img:
    header.create_image(62, 48, image=logo_img)
else:
    header.create_oval(29, 15, 95, 81, fill=CREAM, outline=GOLD, width=2, dash=(3, 3))
    header.create_text(62, 48, text="LOGO", fill=EMERALD, font=(SANS, 8))

header.create_text(114, 38, text="TryzonGuild", fill=CREAM,
                   font=(SERIF, 20, "bold"), anchor="w")
header.create_text(114, 66, text="REMOTE COMMAND CENTER", fill=GOLD,
                   font=(SANS, 9), anchor="w")

tk.Frame(root, bg=GOLD, height=2).pack(fill="x")

# ---------- Body ----------
body = tk.Frame(root, bg=CREAM)
body.pack(fill="both", expand=True, padx=28, pady=20)

tk.Label(body, text="Shop status", bg=CREAM, fg=EMERALD,
         font=(SERIF, 24)).pack(anchor="w")
tk.Frame(body, bg=GOLD, height=2, width=60).pack(anchor="w", pady=(2, 10))

status_label = tk.Label(body, text="Not connected yet", bg=CREAM, fg=EMERALD,
                        font=(SANS, 10), highlightthickness=1,
                        highlightbackground=GOLD, padx=12, pady=2)
status_label.pack(anchor="w", pady=(0, 14))

# Cards: (key in the JSON, caption on the card)
FIELDS = [
    ("orders_today", "Orders today"),
    ("open_repairs", "Open repairs"),
    ("low_stock_items", "Low stock items"),
]
CARD_W, CARD_H = 176, 96

cards = tk.Frame(body, bg=CREAM)
cards.pack(fill="x")
value_items = {}   # key -> (canvas, text item)
card_images = []   # keep references so Tkinter does not drop the pictures

for col, (key, caption) in enumerate(FIELDS):
    card = tk.Canvas(cards, width=CARD_W, height=CARD_H, bg=CREAM, highlightthickness=0)
    card.grid(row=0, column=col, padx=(0 if col == 0 else 8, 0))
    img = make_card(CARD_W, CARD_H)
    if img:
        card_images.append(img)
        card.create_image(0, 0, image=img, anchor="nw")
    else:
        card.create_rectangle(0, 0, CARD_W - 1, CARD_H - 1, fill=EMERALD_LIGHT, outline=GOLD)
    card.create_text(16, 26, text=caption, fill=MUTED, font=(SANS, 9), anchor="w")
    item = card.create_text(16, 62, text="-", fill=GOLD, font=(SERIF, 30), anchor="w")
    value_items[key] = (card, item)

shop_label = tk.Label(body, text="", bg=CREAM, fg=EMERALD,
                      font=(SERIF, 11, "italic"))
shop_label.pack(anchor="w", pady=(14, 0))

message_label = tk.Label(body, text="", bg=NOTICE_BG, fg=EMERALD,
                         font=(SERIF, 12, "italic"), wraplength=520,
                         highlightthickness=1, highlightbackground=GOLD,
                         padx=12, pady=12)


# ---------- Logic ----------
def show_values(data):
    for key, (card, item) in value_items.items():
        card.itemconfig(item, text=str(data.get(key, "-")))


def clear_values():
    for card, item in value_items.values():
        card.itemconfig(item, text="-")


def show_message(text):
    message_label.config(text=text)
    message_label.pack(fill="x", pady=(14, 0))


def hide_message():
    message_label.pack_forget()


def refresh():
    try:
        r = requests.get(API_URL, timeout=3)
        if r.status_code == 200:
            data = r.json()
            show_values(data)
            shop_label.config(text="Shop: " + data.get("shop", "unknown"))
            status_label.config(text="Connected · " + data.get("status", "?").upper())
            hide_message()
        else:
            clear_values()
            status_label.config(text="Server error · " + str(r.status_code))
            show_message("The server answered, but not with the data we expected.")
    except requests.exceptions.ConnectionError:
        clear_values()
        status_label.config(text="Server unreachable")
        show_message("Server unreachable. Start runserver and try again.")
    except requests.exceptions.Timeout:
        clear_values()
        status_label.config(text="Timed out")
        show_message("The server took too long to answer. Try again.")
    except (requests.exceptions.RequestException, ValueError):
        clear_values()
        status_label.config(text="Bad response")
        show_message("Something went wrong reading the server's answer.")


auto_job = None


def auto_tick():
    global auto_job
    refresh()
    auto_job = root.after(REFRESH_MS, auto_tick)


def toggle_auto():
    global auto_job
    if auto_job is not None:
        root.after_cancel(auto_job)
        auto_job = None
    if auto_var.get():
        auto_tick()


# ---------- Controls ----------
controls = tk.Frame(body, bg=CREAM)
controls.pack(anchor="w", pady=(18, 0))

tk.Button(controls, text="Refresh", command=refresh, bg=GOLD, fg=EMERALD,
          activebackground="#D8BC84", activeforeground=EMERALD, relief="flat",
          font=(SANS, 10, "bold"), padx=22, pady=6, cursor="hand2").pack(side="left")

auto_var = tk.BooleanVar(value=False)
tk.Checkbutton(controls, text="Auto-refresh every 10 seconds", variable=auto_var,
               command=toggle_auto, bg=CREAM, fg=EMERALD, activebackground=CREAM,
               selectcolor=CREAM, font=(SANS, 10)).pack(side="left", padx=16)

# ---------- Footer ----------
footer = tk.Canvas(root, width=600, height=34, bg=EMERALD, highlightthickness=0)
footer.pack(side="bottom", fill="x")

silk_footer = make_silk(600, 34)
if silk_footer:
    footer.create_image(0, 0, image=silk_footer, anchor="nw")
footer.create_text(24, 17, text="© 2026 TryzonGuild", fill=MIST,
                   font=(SANS, 9), anchor="w")
footer.create_text(576, 17, text="Data from Django JsonResponse", fill=MIST,
                   font=(SANS, 9), anchor="e")

refresh()  # load the data once when the window opens
root.mainloop()