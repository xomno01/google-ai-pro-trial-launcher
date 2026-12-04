# -*- coding: utf-8 -*-
"""
Google AI Pro Trial - Colorful Pixel-Art Interactive Terminal Launcher
----------------------------------------------------------------------
Giao diện terminal pixel nhiều màu sắc để:
  1. Chọn thiết bị ADB / MuMu đang chạy
  2. Quét các gói dùng thử Google AI Pro $0.00 (sắp xếp từ dài nhất -> ngắn nhất)
  3. Chọn 1 gói, nhiều gói (VD: 1,2,3), hoặc tất cả (A) để đẩy lên Play Store
  4. Giữ nguyên phiên Frida đang sống sau khi bật收银台 để bấm Subscribe không bị văng
"""

import argparse
import ctypes
import math
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import pro_trials  # noqa: E402

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR_SCREEN = "\033[2J\033[H"
CLEAR_LINE = "\033[2K"


def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"


def bg_rgb(r, g, b):
    return f"\033[48;2;{r};{g};{b}m"


def enable_windows_vt():
    """Bật Virtual Terminal Processing + UTF-8 output trên Windows console."""
    if os.name != "nt":
        return True
    try:
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            kernel32.SetConsoleMode(handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING)
        return True
    except Exception:
        return False


def hsv_to_rgb(h, s=0.92, v=1.0):
    """Chuyển hue [0..1) sang RGB 24-bit rực rỡ."""
    h = h % 1.0
    i = int(h * 6.0)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i %= 6
    if i == 0:
        r, g, b = v, t, p
    elif i == 1:
        r, g, b = q, v, p
    elif i == 2:
        r, g, b = p, v, t
    elif i == 3:
        r, g, b = p, q, v
    elif i == 4:
        r, g, b = t, p, v
    else:
        r, g, b = v, p, q
    return int(r * 255), int(g * 255), int(b * 255)


# Pixel-art block logo ("AI PRO" + pixel gem) dùng half-blocks ▀ ▄ █
PIXEL_BANNER = [
    "  ▄▄▄▄   ▄▄▄▄     ▄▄▄▄   ▄▄▄▄   ▄▄▄   ▄     ",
    " ██  ██   ██      ██ ██  ██ ██ ██ ██  █     ",
    " ██████   ██      ████▀  ████▀ ██ ██  █     ",
    " ██  ██  ▄██▄     ██     ██ ██  ███   █████ ",
]

SUB_BADGE = "★ GOOGLE AI PRO 2TB • PIXEL TRIAL LAUNCHER ★"


def render_pixel_banner(phase=0.0, clear=False):
    lines = []
    if clear:
        lines.append("\033[H")
    # Viền pixel trên
    border_top = ""
    for col in range(64):
        r, g, b = hsv_to_rgb((col / 64.0) + phase, 0.85, 0.95)
        ch = "▀" if col % 2 == 0 else "▄"
        border_top += f"{rgb(r, g, b)}{ch}"
    lines.append("  " + border_top + RESET)

    # Pixel gem icon bên trái + chữ AI PRO
    gem = [
        "  ▄██▄  ",
        " ██████ ",
        "  ▀██▀  ",
        "   ▀▀   ",
    ]
    for row_idx, text_row in enumerate(PIXEL_BANNER):
        gem_row = gem[row_idx]
        out_row = "  "
        # Gem pixel màu cyan-magenta dịch chuyển theo phase
        for col_idx, ch in enumerate(gem_row):
            if ch != " ":
                r, g, b = hsv_to_rgb(0.52 + (row_idx * 0.08) + phase * 1.4, 0.95, 1.0)
                out_row += f"{rgb(r, g, b)}{ch}"
            else:
                out_row += " "
        out_row += "  "
        for col_idx, ch in enumerate(text_row):
            if ch != " ":
                hue = (col_idx / max(1, len(text_row))) * 0.75 + (row_idx * 0.07) + phase
                r, g, b = hsv_to_rgb(hue, 0.9, 1.0)
                out_row += f"{rgb(r, g, b)}{ch}"
            else:
                out_row += " "
        lines.append(out_row + RESET)

    # Thanh badge neon
    badge_line = "     "
    for idx, ch in enumerate(SUB_BADGE):
        r, g, b = hsv_to_rgb((idx / len(SUB_BADGE)) + phase * 1.2, 0.75, 1.0)
        badge_line += f"{BOLD}{rgb(r, g, b)}{ch}"
    lines.append(badge_line + RESET)

    # Viền pixel dưới
    border_bot = ""
    for col in range(64):
        r, g, b = hsv_to_rgb((col / 64.0) - phase, 0.85, 0.95)
        ch = "▄" if col % 2 == 0 else "▀"
        border_bot += f"{rgb(r, g, b)}{ch}"
    lines.append("  " + border_bot + RESET)
    return "\n".join(lines)


def play_intro_animation(duration=1.1, fps=20):
    """Chạy animation sóng cầu vồng pixel mượt khi khởi động."""
    sys.stdout.write(CLEAR_SCREEN + HIDE_CURSOR)
    sys.stdout.flush()
    frames = max(1, int(duration * fps))
    try:
        for i in range(frames):
            phase = i / float(frames)
            sys.stdout.write(render_pixel_banner(phase=phase, clear=True) + "\n")
            # Thanh loading pixel bên dưới banner
            bar_w = 48
            filled = int((i + 1) / frames * bar_w)
            bar = "  " + rgb(120, 140, 160) + "["
            for b_idx in range(bar_w):
                if b_idx < filled:
                    r, g, b = hsv_to_rgb((b_idx / bar_w) + phase * 2.0, 0.95, 1.0)
                    bar += f"{rgb(r, g, b)}█"
                else:
                    bar += f"{rgb(55, 60, 75)}░"
            pct = int((i + 1) / frames * 100)
            bar += f"{rgb(120, 140, 160)}] {BOLD}{rgb(255, 230, 110)}{pct:3d}%{RESET}{CLEAR_LINE}\n"
            sys.stdout.write(bar)
            sys.stdout.flush()
            time.sleep(1.0 / fps)
    finally:
        sys.stdout.write(SHOW_CURSOR)
        sys.stdout.flush()


class PixelSpinner:
    """Spinner pixel nhiều màu chạy nền khi chờ quét ADB."""

    GLYPHS = ["▛", "▀", "▜", "▐", "▟", "▄", "▙", "▌"]
    BLOCKS = ["⣀", "⣤", "⣶", "⣿", "⣶", "⣤"]

    def __init__(self, label):
        self.label = label
        self._stop = threading.Event()
        self._thread = None

    def __enter__(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        sys.stdout.write(HIDE_CURSOR)
        sys.stdout.flush()
        self._thread.start()
        return self

    def _run(self):
        tick = 0
        while not self._stop.is_set():
            g_char = self.GLYPHS[tick % len(self.GLYPHS)]
            wave = ""
            for i in range(10):
                blk = self.BLOCKS[(tick + i) % len(self.BLOCKS)]
                r, g, b = hsv_to_rgb((tick * 0.06) + (i * 0.08), 0.95, 1.0)
                wave += f"{rgb(r, g, b)}{blk}"
            r0, g0, b0 = hsv_to_rgb(tick * 0.08, 0.95, 1.0)
            line = (
                f"\r{CLEAR_LINE}  {BOLD}{rgb(r0, g0, b0)}{g_char} "
                f"{rgb(220, 240, 255)}{self.label}  {wave}{RESET}"
            )
            sys.stdout.write(line)
            sys.stdout.flush()
            tick += 1
            self._stop.wait(0.08)

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1.0)
        sys.stdout.write(f"\r{CLEAR_LINE}{SHOW_CURSOR}")
        sys.stdout.flush()


def pixel_box(title, body_lines, accent=(0, 230, 255)):
    """In khung thông báo kiểu pixel ASCII bo màu."""
    ar, ag, ab = accent
    w = 64
    top = f"  {rgb(ar, ag, ab)}╔{'═' * w}╗{RESET}"
    bot = f"  {rgb(ar, ag, ab)}╚{'═' * w}╝{RESET}"
    print(top)
    if title:
        pad = max(0, w - 2 - len(title))
        print(f"  {rgb(ar, ag, ab)}║ {BOLD}{rgb(255, 240, 120)}{title}{' ' * pad} {rgb(ar, ag, ab)}║{RESET}")
        print(f"  {rgb(ar, ag, ab)}╟{'─' * w}╢{RESET}")
    for line in body_lines:
        print(f"  {rgb(ar, ag, ab)}║{RESET} {line}")
    print(bot)


def duration_color(months):
    """Màu highlight theo thời hạn gói dùng thử."""
    if months >= 15:
        return rgb(255, 95, 215)  # Neon pink/magenta cho gói siêu dài 15-18T
    if months >= 12:
        return rgb(80, 255, 160)  # Neon mint cho 12T
    if months >= 4:
        return rgb(80, 215, 255)  # Cyan cho 4-6T
    return rgb(255, 210, 90)      # Gold cho 1-3T


CORE_9_SKUS = [
    ("g1.2tb.ai.18months_eft", 18.0),
    ("g1.2tb.ai.15months_eft", 15.0),
    ("g1.2tb.ai.12months_eft", 12.0),
    ("g1.2tb.ai.subs_variant", 12.0),
    ("g1.2tb.ai.6months_eft", 6.0),
    ("g1.2tb.ai.4months_eft", 4.0),
    ("g1.2tb.ai.3months_eft", 3.0),
    ("g1.play.2tb.ai", 3.0),
    ("g1.2tb.ai.2months_eft", 2.0),
]


def vn_months_label(months):
    """Nhãn thời hạn tiếng Việt (single-width) để không lệch cột bảng."""
    if months <= 0:
        return "?"
    if abs(months - round(months)) < 0.01:
        n = int(round(months))
        if n % 12 == 0 and n >= 12:
            return "%d tháng (%d năm)" % (n, n // 12)
        return "%d tháng" % n
    return "%.1f tháng" % months


def render_trials_table(trials):
    """Hiển thị bảng các gói từ dài nhất -> ngắn nhất với màu pixel."""
    inner_w = 73
    title = "DANH SÁCH GÓI FREE TRIAL ($0.00 HÔM NAY) — CAO ĐẾN THẤP"
    title_pad = max(0, inner_w - 1 - len(title))
    print()
    print(f"  {BOLD}{rgb(0, 240, 255)}▛{'▀' * inner_w}▜{RESET}")
    print(
        f"  {BOLD}{rgb(0, 240, 255)}▌{RESET} "
        f"{BOLD}{rgb(255, 235, 110)}{title}"
        f"{' ' * title_pad}{BOLD}{rgb(0, 240, 255)}▐{RESET}"
    )
    print(f"  {rgb(0, 240, 255)}╠{'═' * inner_w}╣{RESET}")
    header = (
        f"  {rgb(0, 240, 255)}║{RESET} "
        f"{BOLD}{rgb(180, 195, 220)}{'#':<4} {'SKU':<29} {'OFFER':<16} {'THỜI HẠN':<19}{RESET}"
        f" {rgb(0, 240, 255)}║{RESET}"
    )
    print(header)
    print(f"  {rgb(0, 240, 255)}╟{'─' * inner_w}╢{RESET}")

    found_skus = {t["product"] for t in trials}
    for idx, t in enumerate(trials, 1):
        dcol = duration_color(t["months"])
        label = vn_months_label(t["months"])
        badge = "★ " if t["months"] >= 12 else "▪ "
        idx_col = f"[{idx}]".ljust(4)
        dur_col = f"{badge}{label}".ljust(19)
        row_str = (
            f"  {rgb(0, 240, 255)}║{RESET} "
            f"{BOLD}{rgb(255, 190, 80)}{idx_col}{RESET} "
            f"{rgb(235, 245, 255)}{t['product']:<29} "
            f"{rgb(145, 165, 195)}{t['offerId']:<16} "
            f"{BOLD}{dcol}{dur_col}{RESET} "
            f"{rgb(0, 240, 255)}║{RESET}"
        )
        print(row_str)

    missing = [(sku, m) for sku, m in CORE_9_SKUS if sku not in found_skus]
    if missing:
        print(f"  {rgb(0, 240, 255)}╟{'─' * inner_w}╢{RESET}")
        for sku, months in missing:
            short_dur = f"({vn_months_label(months).split(' (')[0]})"
            row_str = (
                f"  {rgb(0, 240, 255)}║{RESET} "
                f"{DIM}{rgb(110, 120, 140)}{'[-]':<4} "
                f"{sku:<29} "
                f"{short_dur:<16} "
                f"{'Hết suất / đã dùng':<19}{RESET} "
                f"{rgb(0, 240, 255)}║{RESET}"
            )
            print(row_str)

    print(f"  {BOLD}{rgb(0, 240, 255)}▙{'▄' * inner_w}▟{RESET}")
    missing_note = f" {rgb(170, 190, 210)}• Ẩn/đã dùng: {BOLD}{rgb(145, 155, 175)}{len(missing)} gói{RESET}" if missing else ""
    print(
        f"  {rgb(170, 190, 210)}Khả dụng: {BOLD}{rgb(80, 255, 160)}{len(trials)} gói $0.00{RESET}"
        f"{missing_note} "
        f"{rgb(170, 190, 210)}• Khuyên test từ {BOLD}{rgb(255, 95, 215)}[1]{RESET} "
        f"{rgb(170, 190, 210)}trở xuống.{RESET}"
    )


def choose_device_interactive():
    """Quét và cho người dùng chọn thiết bị ADB / MuMu."""
    with PixelSpinner("Đang quét thiết bị ADB / MuMu..."):
        devices = pro_trials.list_devices()

    print()
    if not devices:
        pixel_box(
            "CHƯA TÌM THẤY THIẾT BỊ ONLINE",
            [
                f"{rgb(255, 120, 120)}Không thấy MuMu/LDPlayer nào bật ADB.{RESET}",
                f"{rgb(210, 220, 235)}Hãy mở MuMu (bật Root + ADB), hoặc nhập tay serial bên dưới.{RESET}",
            ],
            accent=(255, 90, 110),
        )
        raw = input(f"\n  {BOLD}{rgb(255, 220, 100)}Nhập serial (Enter để thoát): {RESET}").strip()
        return raw or None

    lines = []
    for i, dev in enumerate(devices, 1):
        tag = f"{rgb(80, 255, 160)}(mặc định){RESET}" if i == 1 else ""
        lines.append(f"{BOLD}{rgb(255, 190, 80)}[{i}]{RESET} {rgb(230, 245, 255)}{dev}{RESET} {tag}")
    pixel_box("THIẾT BỊ ONLINE", lines, accent=(80, 255, 160))

    raw = input(
        f"\n  {BOLD}{rgb(0, 240, 255)}Chọn số thiết bị [1] hoặc nhập serial: {RESET}"
    ).strip()
    if not raw:
        return devices[0]
    if raw.isdigit():
        idx = int(raw)
        if 1 <= idx <= len(devices):
            return devices[idx - 1]
    return raw


def parse_selection(raw, trials):
    """Phân tích input chọn gói: '1', '1,2,3', '1 3', 'A', 'R', 'Q'."""
    cleaned = "".join(ch for ch in raw if ch.isprintable())
    text = cleaned.strip().lower()
    if text in ("q", "quit", "exit"):
        return ("quit", [])
    if text in ("r", "rescan", "refresh"):
        return ("rescan", [])
    if text in ("a", "all"):
        # Sắp xếp ngắn -> dài khi stack theo đúng logic của pro_trials
        return ("launch", sorted(trials, key=lambda x: x["months"]))

    tokens = [tok for tok in text.replace(",", " ").split() if tok]
    if not tokens:
        return ("invalid", [])

    picked = []
    seen_idx = set()
    for tok in tokens:
        if not tok.isdigit():
            return ("invalid", [])
        idx = int(tok)
        if idx < 1 or idx > len(trials):
            return ("invalid", [])
        if idx not in seen_idx:
            seen_idx.add(idx)
            picked.append(trials[idx - 1])

    picked.sort(key=lambda x: x["months"])
    return ("launch", picked)


def print_controls_help():
    print()
    print(f"  {BOLD}{rgb(255, 220, 100)}LỆNH CHỌN GÓI:{RESET}")
    print(f"    {rgb(80, 255, 160)}• Nhập 1 số{RESET}       (VD: {BOLD}1{RESET})       -> Mở riêng gói đó trên Play Store")
    print(f"    {rgb(80, 215, 255)}• Nhập nhiều số{RESET}   (VD: {BOLD}1,2,3{RESET})   -> Gộp (stack) các gói đã chọn")
    print(f"    {rgb(255, 95, 215)}• Nhập A{RESET}                     -> Gộp tất cả các gói tìm được")
    print(f"    {rgb(255, 190, 80)}• Nhập R{RESET}                     -> Quét lại danh sách SKU")
    print(f"    {rgb(255, 105, 120)}• Nhập Q{RESET}                     -> Thoát (ngắt phiên Frida)")


def run_demo():
    """Chế độ demo kiểm tra render giao diện không cần thiết bị thật."""
    play_intro_animation(duration=0.45, fps=15)
    sample = [
        {"product": "g1.2tb.ai.18months_eft", "offerId": "eft-18months", "token": "T1", "period": "P18M", "months": 18.0},
        {"product": "g1.2tb.ai.15months_eft", "offerId": "eft-15months", "token": "T2", "period": "P15M", "months": 15.0},
        {"product": "g1.2tb.ai.12months_eft", "offerId": "eft-12months", "token": "T3", "period": "P1Y", "months": 12.0},
        {"product": "g1.2tb.ai.6months_eft", "offerId": "eft-6months", "token": "T4", "period": "P6M", "months": 6.0},
        {"product": "g1.2tb.ai.2months_eft", "offerId": "eft-2months", "token": "T5", "period": "P2M", "months": 2.0},
    ]
    render_trials_table(sample)
    print_controls_help()
    print(f"\n  {rgb(80, 255, 160)}[OK] Demo render hoàn tất.{RESET}")
    return 0


def main():
    enable_windows_vt()
    ap = argparse.ArgumentParser(description="Pixel TUI launcher cho Google AI Pro trial")
    ap.add_argument("--serial", default=None, help="Chỉ định sẵn serial ADB")
    ap.add_argument("--no-anim", action="store_true", help="Bỏ qua intro animation")
    ap.add_argument("--demo", action="store_true", help="Chạy thử render UI không cần thiết bị")
    args = ap.parse_args()

    if args.demo:
        return run_demo()

    if not args.no_anim:
        play_intro_animation(duration=1.1, fps=20)
    else:
        print(render_pixel_banner(phase=0.15, clear=False))

    serial = args.serial or choose_device_interactive()
    if not serial:
        print(f"\n  {rgb(255, 105, 120)}[X] Đã hủy do chưa chọn thiết bị.{RESET}")
        return 1

    print(f"\n  {BOLD}{rgb(80, 255, 160)}► Đang kết nối MuMu/ADB: {rgb(255, 235, 110)}{serial}{RESET}")
    print(f"  {rgb(160, 175, 195)}(Đang khởi động Google One & nạp Frida bridge, vui lòng đợi ~20-30s...){RESET}\n")

    M = pro_trials.load_bridge(serial)
    try:
        with M.FridaBridge() as bridge:
            trials = pro_trials.scan_trials(bridge, pro_trials.CANDIDATE_SKUS)
            if trials is None:
                return 1
            trials.sort(key=lambda x: x["months"], reverse=True)

            while True:
                if not trials:
                    pixel_box(
                        "KHÔNG CÓ GÓI FREE TRIAL",
                        [f"{rgb(255, 120, 120)}Tài khoản này không còn gói $0.00 khả dụng.{RESET}"],
                        accent=(255, 90, 110),
                    )
                    cmd = input(f"\n  {rgb(255, 220, 100)}Nhập R để quét lại, Q để thoát: {RESET}").strip().lower()
                    if cmd == "r":
                        trials = pro_trials.scan_trials(bridge, pro_trials.CANDIDATE_SKUS) or []
                        trials.sort(key=lambda x: x["months"], reverse=True)
                        continue
                    return 0

                render_trials_table(trials)
                print_controls_help()

                raw = input(f"\n  {BOLD}{rgb(0, 240, 255)}Chọn gói > {RESET}")
                action, picked = parse_selection(raw, trials)

                if action == "quit":
                    print(f"\n  {rgb(170, 190, 210)}Đang đóng phiên Frida an toàn... Tạm biệt бро!{RESET}")
                    return 0
                if action == "rescan":
                    print(f"\n  {rgb(80, 215, 255)}Đang quét lại danh sách SKU...{RESET}")
                    trials = pro_trials.scan_trials(bridge, pro_trials.CANDIDATE_SKUS) or []
                    trials.sort(key=lambda x: x["months"], reverse=True)
                    continue
                if action == "invalid":
                    print(f"\n  {rgb(255, 110, 120)}[!] Lựa chọn không hợp lệ. Nhập số từ 1-{len(trials)}, nhiều số cách nhau dấu phẩy, A, R hoặc Q.{RESET}")
                    continue

                names = ", ".join(f"{t['product']} ({vn_months_label(t['months'])})" for t in picked)
                print(f"\n  {BOLD}{rgb(255, 95, 215)}► Đang mở thanh toán cho {len(picked)} gói:{RESET} {rgb(235, 245, 255)}{names}{RESET}", flush=True)
                ok = pro_trials.launch_stack(bridge, picked)
                if ok:
                    pixel_box(
                        "HỘP THOẠI PLAY STORE ĐANG MỞ (FRIDA VẪN ĐANG GIỮ PHIÊN)",
                        [
                            f"{rgb(80, 255, 160)}• Kiểm tra trên MuMu: hôm nay phải là US$0.00 / 0đ{RESET}",
                            f"{rgb(255, 235, 110)}• Bấm [Subscribe] 2 lần và giữ mạng ổn định 15 giây lúc xử lý{RESET}",
                            f"{rgb(145, 200, 255)}• Nếu nick không ăn gói này: đóng popup rồi thử gói khác ngay!{RESET}",
                        ],
                        accent=(255, 95, 215),
                    )
                else:
                    print(f"\n  {rgb(255, 110, 120)}[X] Mở hộp thoại thất bại. Có thể thử lại hoặc chọn gói khác.{RESET}")

                nxt = input(f"\n  {BOLD}{rgb(255, 220, 100)}Nhấn [Enter] để quay lại chọn gói khác (hoặc gõ Q để thoát): {RESET}").strip().lower()
                if nxt in ("q", "quit", "exit"):
                    print(f"\n  {rgb(170, 190, 210)}Đang đóng phiên Frida an toàn...{RESET}")
                    return 0
    except KeyboardInterrupt:
        print(f"\n\n  {rgb(255, 190, 80)}Đã ngắt bởi người dùng (Ctrl+C).{RESET}")
        return 0
    except Exception as exc:
        print(f"\n  {rgb(255, 100, 110)}[X] Lỗi runtime: {exc}{RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
