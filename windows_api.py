"""Ekran goruntusu, imlec ve on plandaki pencere. Hepsi standart Windows cagrilari;
oyunun surecine baglanmaz, bellegini okumaz."""
import ctypes, os, sys, threading
import cv2
import mss
import numpy as np

WIN = sys.platform == "win32"
_yerel = threading.local()
if WIN:
    from ctypes import wintypes
    u32 = ctypes.WinDLL("user32")
    u32.GetForegroundWindow.restype = wintypes.HWND
    u32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    u32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]

    class _CI(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD),
                    ("hCursor", wintypes.HANDLE), ("pt", wintypes.POINT)]


def imlec():
    """(x, y, gorunur mu)"""
    if not WIN:
        return 0, 0, True
    c = _CI()
    c.cbSize = ctypes.sizeof(c)
    if not u32.GetCursorInfo(ctypes.byref(c)):
        return 0, 0, False
    return c.pt.x, c.pt.y, c.flags == 1


def on_pencere():
    """(baslik, bizim pencere mi)"""
    if not WIN:
        return "", False
    h = u32.GetForegroundWindow()
    if not h:
        return "", False
    b = ctypes.create_unicode_buffer(256)
    u32.GetWindowTextW(h, b, 256)
    pid = wintypes.DWORD()
    u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return b.value, pid.value == os.getpid()


def sade(t):
    return "".join(t.split()).upper()


def oyun_onde(baslik):
    t, biz = on_pencere()
    if biz:
        return False
    if baslik:
        return sade(t) == sade(baslik)
    # Tarayici sekmeleri karismasin diye yalnizca kisa basliklar
    return sade(t).startswith("ROBRUN") and len(sade(t)) <= 24


def _mss():
    if not hasattr(_yerel, "s"):
        _yerel.s = mss.mss()
    return _yerel.s


def monitor():
    x, y, _ = imlec()
    ms = _mss().monitors
    return next((m for m in ms[1:] if m["left"] <= x < m["left"] + m["width"]
                 and m["top"] <= y < m["top"] + m["height"]), ms[1])


def oyun_alani(m):
    """On plandaki pencerenin ic alani, monitore gore (x, y, w, h). Bizim penceremizse tum monitor."""
    tum = (0, 0, m["width"], m["height"])
    if not WIN or on_pencere()[1]:
        return tum
    h = u32.GetForegroundWindow()
    r, p = wintypes.RECT(), wintypes.POINT()
    if not h or not u32.GetClientRect(wintypes.HWND(h), ctypes.byref(r)) \
            or not u32.ClientToScreen(wintypes.HWND(h), ctypes.byref(p)):
        return tum
    x0, y0 = max(0, p.x - m["left"]), max(0, p.y - m["top"])
    x1 = min(m["width"], p.x - m["left"] + r.right)
    y1 = min(m["height"], p.y - m["top"] + r.bottom)
    return (x0, y0, x1 - x0, y1 - y0) if x1 - x0 >= 600 and y1 - y0 >= 400 else tum


def yakala(m, x=0, y=0, w=None, h=None):
    x, y = max(0, x), max(0, y)
    w = min(w or m["width"], m["width"] - x)
    h = min(h or m["height"], m["height"] - y)
    if w <= 0 or h <= 0:
        return None
    g = _mss().grab({"left": m["left"] + x, "top": m["top"] + y, "width": w, "height": h})
    return cv2.cvtColor(np.asarray(g), cv2.COLOR_BGRA2BGR)


def oncelik_dusur():
    if WIN:
        k = ctypes.WinDLL("kernel32")
        k.GetCurrentProcess.restype = wintypes.HANDLE
        k.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL: oyun once gelir


def tuslari_dinle(tuslar, cagir, hata):
    """tuslar: ['F8', 'F9']; cagir(i) kendi is parcaciginda calisir."""
    if not WIN:
        return

    def dongu():
        for i, t in enumerate(tuslar):
            t = str(t).upper()
            no = int(t[1:]) if t[:1] == "F" and t[1:].isdigit() else 0
            if not 1 <= no <= 24 or not u32.RegisterHotKey(None, i + 1, 0x4000, 0x6F + no):
                hata(t)
        msg = wintypes.MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == 0x0312:
                cagir(msg.wParam - 1)
    threading.Thread(target=dongu, daemon=True).start()
