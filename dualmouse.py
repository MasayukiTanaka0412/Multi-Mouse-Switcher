# -*- coding: utf-8 -*-
"""
Windows only
Multi-mouse switcher PoC using Raw Input + ctypes

機能:
- 物理マウスごとに最後のカーソル位置を記憶
- そのマウスが動いたら、その保存位置から再開
- ボタン押下/解放時も、そのマウスの保存位置へ実カーソルを移動
- デバイス切り替え時に、そのデバイスの保存位置へワープ
- クリック後の切り替えで保存位置が壊れにくいように改善

注意:
- Windowsの実カーソルは1個だけ
- 複数人同時操作や高速切り替えではカーソルが飛びやすい
- 一部アプリ、ゲーム、管理者権限アプリ、RDPでは期待通り動かないことがある
- PoC用途向け
"""

import ctypes
from ctypes import wintypes
import sys

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# =========================================================
# Constants
# =========================================================
WM_DESTROY = 0x0002
WM_INPUT = 0x00FF

RID_INPUT = 0x10000003
RIM_TYPEMOUSE = 0
RIM_TYPEKEYBOARD = 1
RIM_TYPEHID = 2

HID_USAGE_PAGE_GENERIC = 0x01
HID_USAGE_GENERIC_MOUSE = 0x02

RIDEV_INPUTSINK = 0x00000100
# 必要なら試せるが、まずは無効のまま推奨
# RIDEV_NOLEGACY = 0x00000030

MOUSE_MOVE_RELATIVE = 0x00
MOUSE_MOVE_ABSOLUTE = 0x01
MOUSE_VIRTUAL_DESKTOP = 0x02

RI_MOUSE_LEFT_BUTTON_DOWN = 0x0001
RI_MOUSE_LEFT_BUTTON_UP = 0x0002
RI_MOUSE_RIGHT_BUTTON_DOWN = 0x0004
RI_MOUSE_RIGHT_BUTTON_UP = 0x0008
RI_MOUSE_MIDDLE_BUTTON_DOWN = 0x0010
RI_MOUSE_MIDDLE_BUTTON_UP = 0x0020
RI_MOUSE_BUTTON_4_DOWN = 0x0040
RI_MOUSE_BUTTON_4_UP = 0x0080
RI_MOUSE_BUTTON_5_DOWN = 0x0100
RI_MOUSE_BUTTON_5_UP = 0x0200
RI_MOUSE_WHEEL = 0x0400
RI_MOUSE_HWHEEL = 0x0800

CS_HREDRAW = 0x0002
CS_VREDRAW = 0x0001

WS_OVERLAPPEDWINDOW = 0x00CF0000
SW_SHOW = 5

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

# =========================================================
# Basic Win32 types
# =========================================================
ULONG_PTR = wintypes.WPARAM
LONG = wintypes.LONG
USHORT = wintypes.USHORT
DWORD = wintypes.DWORD
UINT = wintypes.UINT
HANDLE = wintypes.HANDLE
HWND = wintypes.HWND
WPARAM = wintypes.WPARAM
LPARAM = wintypes.LPARAM
LRESULT = wintypes.LPARAM
HINSTANCE = wintypes.HINSTANCE
HICON = wintypes.HANDLE
HCURSOR = wintypes.HANDLE
HBRUSH = wintypes.HANDLE
LPCWSTR = wintypes.LPCWSTR

# =========================================================
# Structures
# =========================================================
class POINT(ctypes.Structure):
    _fields_ = [
        ("x", LONG),
        ("y", LONG),
    ]


class RAWINPUTDEVICE(ctypes.Structure):
    _fields_ = [
        ("usUsagePage", USHORT),
        ("usUsage", USHORT),
        ("dwFlags", DWORD),
        ("hwndTarget", HWND),
    ]


class RAWINPUTHEADER(ctypes.Structure):
    _fields_ = [
        ("dwType", DWORD),
        ("dwSize", DWORD),
        ("hDevice", HANDLE),
        ("wParam", WPARAM),
    ]


class RAWMOUSE_BUTTONS_STRUCT(ctypes.Structure):
    _fields_ = [
        ("usButtonFlags", USHORT),
        ("usButtonData", USHORT),
    ]


class RAWMOUSE_BUTTONS_UNION(ctypes.Union):
    _anonymous_ = ("buttons",)
    _fields_ = [
        ("ulButtons", DWORD),
        ("buttons", RAWMOUSE_BUTTONS_STRUCT),
    ]


class RAWMOUSE(ctypes.Structure):
    _anonymous_ = ("uButtons",)
    _fields_ = [
        ("usFlags", USHORT),
        ("uButtons", RAWMOUSE_BUTTONS_UNION),
        ("ulRawButtons", DWORD),
        ("lLastX", LONG),
        ("lLastY", LONG),
        ("ulExtraInformation", DWORD),
    ]


class RAWKEYBOARD(ctypes.Structure):
    _fields_ = [
        ("MakeCode", USHORT),
        ("Flags", USHORT),
        ("Reserved", USHORT),
        ("VKey", USHORT),
        ("Message", UINT),
        ("ExtraInformation", ULONG_PTR),
    ]


class RAWHID(ctypes.Structure):
    _fields_ = [
        ("dwSizeHid", DWORD),
        ("dwCount", DWORD),
        ("bRawData", ctypes.c_byte * 1),  # variable length placeholder
    ]


class RAWINPUTUNION(ctypes.Union):
    _fields_ = [
        ("mouse", RAWMOUSE),
        ("keyboard", RAWKEYBOARD),
        ("hid", RAWHID),
    ]


class RAWINPUT(ctypes.Structure):
    _anonymous_ = ("data",)
    _fields_ = [
        ("header", RAWINPUTHEADER),
        ("data", RAWINPUTUNION),
    ]


WNDPROC = ctypes.WINFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [
        ("style", UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", HINSTANCE),
        ("hIcon", HICON),
        ("hCursor", HCURSOR),
        ("hbrBackground", HBRUSH),
        ("lpszMenuName", LPCWSTR),
        ("lpszClassName", LPCWSTR),
    ]


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", HWND),
        ("message", UINT),
        ("wParam", WPARAM),
        ("lParam", LPARAM),
        ("time", DWORD),
        ("pt", POINT),
    ]


# =========================================================
# Function prototypes
# =========================================================
user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.SetCursorPos.restype = wintypes.BOOL

user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.GetSystemMetrics.restype = ctypes.c_int

user32.RegisterRawInputDevices.argtypes = [
    ctypes.POINTER(RAWINPUTDEVICE),
    UINT,
    UINT,
]
user32.RegisterRawInputDevices.restype = wintypes.BOOL

user32.GetRawInputData.argtypes = [
    HANDLE,
    UINT,
    ctypes.c_void_p,
    ctypes.POINTER(UINT),
    UINT,
]
user32.GetRawInputData.restype = UINT

user32.DefWindowProcW.argtypes = [HWND, UINT, WPARAM, LPARAM]
user32.DefWindowProcW.restype = LRESULT

user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
user32.RegisterClassW.restype = wintypes.ATOM

user32.CreateWindowExW.argtypes = [
    DWORD, LPCWSTR, LPCWSTR, DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    HWND, HANDLE, HINSTANCE, ctypes.c_void_p
]
user32.CreateWindowExW.restype = HWND

user32.ShowWindow.argtypes = [HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL

user32.UpdateWindow.argtypes = [HWND]
user32.UpdateWindow.restype = wintypes.BOOL

user32.GetMessageW.argtypes = [ctypes.POINTER(MSG), HWND, UINT, UINT]
user32.GetMessageW.restype = wintypes.BOOL

user32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
user32.TranslateMessage.restype = wintypes.BOOL

user32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
user32.DispatchMessageW.restype = LRESULT

user32.PostQuitMessage.argtypes = [ctypes.c_int]
user32.PostQuitMessage.restype = None

kernel32.GetModuleHandleW.argtypes = [LPCWSTR]
kernel32.GetModuleHandleW.restype = HINSTANCE

# =========================================================
# State
# =========================================================
device_positions = {}
last_active_device = None
suppress_next_move_for_device = None

# =========================================================
# Helpers
# =========================================================
def get_cursor_pos():
    pt = POINT()
    if not user32.GetCursorPos(ctypes.byref(pt)):
        raise ctypes.WinError()
    return pt.x, pt.y


def set_cursor_pos(x, y):
    if not user32.SetCursorPos(int(x), int(y)):
        raise ctypes.WinError()


def get_virtual_screen_rect():
    left = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    top = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    width = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    height = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    return left, top, left + width - 1, top + height - 1


def clamp_to_virtual_screen(x, y):
    left, top, right, bottom = get_virtual_screen_rect()
    x = max(left, min(right, x))
    y = max(top, min(bottom, y))
    return x, y


def device_key(hdevice):
    return int(ctypes.cast(hdevice, ctypes.c_void_p).value or 0)


def ensure_device_position(dev):
    if dev not in device_positions:
        x, y = get_cursor_pos()
        device_positions[dev] = [x, y]
        print(f"[new ] dev={dev} start=({x},{y})")
    return device_positions[dev]


def describe_buttons(button_flags):
    names = []
    if button_flags & RI_MOUSE_LEFT_BUTTON_DOWN:
        names.append("L_DOWN")
    if button_flags & RI_MOUSE_LEFT_BUTTON_UP:
        names.append("L_UP")
    if button_flags & RI_MOUSE_RIGHT_BUTTON_DOWN:
        names.append("R_DOWN")
    if button_flags & RI_MOUSE_RIGHT_BUTTON_UP:
        names.append("R_UP")
    if button_flags & RI_MOUSE_MIDDLE_BUTTON_DOWN:
        names.append("M_DOWN")
    if button_flags & RI_MOUSE_MIDDLE_BUTTON_UP:
        names.append("M_UP")
    if button_flags & RI_MOUSE_BUTTON_4_DOWN:
        names.append("X1_DOWN")
    if button_flags & RI_MOUSE_BUTTON_4_UP:
        names.append("X1_UP")
    if button_flags & RI_MOUSE_BUTTON_5_DOWN:
        names.append("X2_DOWN")
    if button_flags & RI_MOUSE_BUTTON_5_UP:
        names.append("X2_UP")
    if button_flags & RI_MOUSE_WHEEL:
        names.append("WHEEL")
    if button_flags & RI_MOUSE_HWHEEL:
        names.append("HWHEEL")
    return "|".join(names) if names else "-"


def update_device_position_from_raw(mouse, pos):
    x, y = pos

    if mouse.usFlags & MOUSE_MOVE_ABSOLUTE:
        left, top, right, bottom = get_virtual_screen_rect()
        width = max(1, right - left)
        height = max(1, bottom - top)

        x = left + int((mouse.lLastX / 65535.0) * width)
        y = top + int((mouse.lLastY / 65535.0) * height)
    else:
        x += int(mouse.lLastX)
        y += int(mouse.lLastY)

    x, y = clamp_to_virtual_screen(x, y)
    pos[0], pos[1] = x, y
    return x, y


def warp_to_saved_position(dev, pos):
    global suppress_next_move_for_device

    x, y = pos[0], pos[1]
    set_cursor_pos(x, y)
    pos[0], pos[1] = x, y
    suppress_next_move_for_device = dev
    print(f"[warp] dev={dev} pos=({x},{y})")


# =========================================================
# Raw input handling
# =========================================================
def handle_raw_input(lparam):
    global last_active_device, suppress_next_move_for_device

    size = UINT(0)
    header_size = ctypes.sizeof(RAWINPUTHEADER)

    res = user32.GetRawInputData(
        HANDLE(lparam),
        RID_INPUT,
        None,
        ctypes.byref(size),
        header_size
    )
    if res == 0xFFFFFFFF:
        raise ctypes.WinError()

    if size.value < ctypes.sizeof(RAWINPUT):
        raise RuntimeError(f"Unexpected raw input size: {size.value}")

    buf = ctypes.create_string_buffer(size.value)

    res = user32.GetRawInputData(
        HANDLE(lparam),
        RID_INPUT,
        buf,
        ctypes.byref(size),
        header_size
    )
    if res == 0xFFFFFFFF:
        raise ctypes.WinError()

    raw = ctypes.cast(buf, ctypes.POINTER(RAWINPUT)).contents

    if raw.header.dwType != RIM_TYPEMOUSE:
        return

    dev = device_key(raw.header.hDevice)
    pos = ensure_device_position(dev)

    moved = (raw.mouse.lLastX != 0 or raw.mouse.lLastY != 0)
    button_flags = raw.mouse.usButtonFlags

    switched = (last_active_device is not None and last_active_device != dev)

    # 別デバイスへ切り替わった瞬間は、
    # まずそのデバイスの保存位置へカーソルを戻す
    if switched:
        warp_to_saved_position(dev, pos)

    # ワープ直後に同じデバイスから来る小さな移動は、
    # ワープ由来のズレとして1回だけ無視してみる
    if moved and suppress_next_move_for_device == dev:
        suppress_next_move_for_device = None
        last_active_device = dev
        print(
            f"[skip] dev={dev} dx={raw.mouse.lLastX} dy={raw.mouse.lLastY} "
            f"(ignored once after warp)"
        )
        return

    if moved:
        x, y = update_device_position_from_raw(raw.mouse, pos)
        set_cursor_pos(x, y)
        pos[0], pos[1] = x, y
        last_active_device = dev
        suppress_next_move_for_device = None

        print(
            f"[move] dev={dev} pos=({x},{y}) "
            f"dx={raw.mouse.lLastX} dy={raw.mouse.lLastY}"
        )

    # クリックやホイール時も、そのマウスの保存位置へ寄せる
    if button_flags:
        x, y = pos[0], pos[1]
        set_cursor_pos(x, y)

        # 保存位置を再確定
        pos[0], pos[1] = x, y
        last_active_device = dev
        suppress_next_move_for_device = dev

        extra = ""
        if button_flags & (RI_MOUSE_WHEEL | RI_MOUSE_HWHEEL):
            wheel_delta = ctypes.c_short(raw.mouse.usButtonData).value
            extra = f" data={wheel_delta}"

        print(
            f"[btn ] dev={dev} pos=({x},{y}) "
            f"flags={describe_buttons(button_flags)}{extra}"
        )


def register_for_raw_mouse(hwnd):
    rid = RAWINPUTDEVICE()
    rid.usUsagePage = HID_USAGE_PAGE_GENERIC
    rid.usUsage = HID_USAGE_GENERIC_MOUSE
    rid.dwFlags = RIDEV_INPUTSINK
    rid.hwndTarget = hwnd

    if not user32.RegisterRawInputDevices(
        ctypes.byref(rid),
        1,
        ctypes.sizeof(RAWINPUTDEVICE)
    ):
        raise ctypes.WinError()


# =========================================================
# Window proc
# =========================================================
@WNDPROC
def wndproc(hwnd, msg, wparam, lparam):
    if msg == WM_INPUT:
        try:
            handle_raw_input(lparam)
        except Exception as e:
            print(f"handle_raw_input error: {e}", file=sys.stderr)
        return 0

    if msg == WM_DESTROY:
        user32.PostQuitMessage(0)
        return 0

    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)


# =========================================================
# Main
# =========================================================
def main():
    hinstance = kernel32.GetModuleHandleW(None)
    class_name = "MultiMouseSwitcherWindow"

    wc = WNDCLASSW()
    wc.style = CS_HREDRAW | CS_VREDRAW
    wc.lpfnWndProc = wndproc
    wc.cbClsExtra = 0
    wc.cbWndExtra = 0
    wc.hInstance = hinstance
    wc.hIcon = None
    wc.hCursor = None
    wc.hbrBackground = None
    wc.lpszMenuName = None
    wc.lpszClassName = class_name

    atom = user32.RegisterClassW(ctypes.byref(wc))
    if not atom:
        raise ctypes.WinError()

    hwnd = user32.CreateWindowExW(
        0,
        class_name,
        "Multi Mouse Switcher (close this window to exit)",
        WS_OVERLAPPEDWINDOW,
        100, 100, 620, 160,
        None,
        None,
        hinstance,
        None
    )
    if not hwnd:
        raise ctypes.WinError()

    user32.ShowWindow(hwnd, SW_SHOW)
    user32.UpdateWindow(hwnd)

    register_for_raw_mouse(hwnd)

    print("Started.")
    print("Close the small window to exit.")
    print("Move multiple physical mice.")
    print("Each device resumes from its own last saved position.")
    print("On device switch, the real cursor warps to that device's saved position.")
    print("Button events also re-anchor the cursor to that device's saved position.")
    print("-" * 80)

    msg = MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))


if __name__ == "__main__":
    main()