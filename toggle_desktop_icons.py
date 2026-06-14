import win32gui
import win32con
import tkinter as tk
import colorsys
from PIL import Image
import ctypes

def get_wallpaper():
    SPI_GETDESKWALLPAPER = 0x0073
    buffer = ctypes.create_unicode_buffer(260)
    ctypes.windll.user32.SystemParametersInfoW(
        SPI_GETDESKWALLPAPER, len(buffer), buffer, 0
    )
    return buffer.value

def get_accent_color():
    try:
        img = Image.open(get_wallpaper()).convert("RGB")
        img.thumbnail((150, 150))
        pixels = list(img.getdata())
        best, score_best = (176,0,255), -1
        for r,g,b in pixels[::20]:
            h,s,v = colorsys.rgb_to_hsv(r/255,g/255,b/255)
            score = s*v
            if score > score_best:
                best, score_best = (r,g,b), score
        return "#%02x%02x%02x" % best
    except:
        return "#B000FF"

def find_folder_view():
    progman = win32gui.FindWindow("Progman", None)
    shell = win32gui.FindWindowEx(progman, 0, "SHELLDLL_DefView", None)
    if shell:
        return win32gui.FindWindowEx(shell, 0, "SysListView32", "FolderView")
    return None

def round_window(root, width, height, radius):
    hwnd = root.winfo_id()
    region = ctypes.windll.gdi32.CreateRoundRectRgn(
        0, 0, width + 1, height + 1, radius, radius
    )
    ctypes.windll.user32.SetWindowRgn(hwnd, region, True)

def show_notification(hidden):
    color = get_accent_color()

    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.94)

    width, height = 420, 120
    x = root.winfo_screenwidth() - width - 20
    y = 20

    root.geometry(f"{width}x{height}+{x}+{y}")
    root.configure(bg="#0f1117")
    root.update_idletasks()
    round_window(root, width, height, 35)

    bar = tk.Frame(root, bg=color, width=6)
    bar.pack(side="left", fill="y")

    title = tk.Label(
        root,
        text="Ярлыки скрыты" if hidden else "Ярлыки показаны",
        fg="white",
        bg="#0f1117",
        font=("Segoe UI", 18, "bold")
    )
    title.place(x=30, y=20)

    status = tk.Label(
        root,
        text="Активировано" if hidden else "Деактивировано",
        fg=color,
        bg="#0f1117",
        font=("Segoe UI", 11, "bold")
    )
    status.place(x=32, y=58)

    author = tk.Label(
        root,
        text="By Parf",
        fg="#9aa0aa",
        bg="#0f1117",
        font=("Segoe UI", 10)
    )
    author.place(x=32, y=85)

    root.after(3000, root.destroy)
    root.mainloop()

hwnd = find_folder_view()
if hwnd:
    visible = win32gui.IsWindowVisible(hwnd)
    if visible:
        win32gui.ShowWindow(hwnd, win32con.SW_HIDE)
        show_notification(True)
    else:
        win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        show_notification(False)