"""Animations, colors and keyboard input for cli.py (Windows)."""
import msvcrt
import os
import random
import sys
import threading
import time

RAINBOW = [196, 202, 208, 214, 226, 154, 46, 49, 51, 39, 27, 93, 129, 201, 198]
GLYPHS = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&*+=?@"
BANNER = r"""
   ____ _   _   _    ____  ____
  / ___| | | | / \  |  _ \|  _ \
 | |  _| | | |/ _ \ | |_) | | | |
 | |_| | |_| / ___ \|  _ <| |_| |
  \____|\___/_/   \_\_| \_\____/
""".strip("\n").split("\n")


def c(text, color):
    return f"\033[1;38;5;{color}m{text}\033[0m"


def rainbow(text, phase=0):
    return "".join(c(ch, RAINBOW[(i // 2 + phase) % len(RAINBOW)])
                   for i, ch in enumerate(text))


def out(text="", end="\n"):
    sys.stdout.write(text + end)
    sys.stdout.flush()


def typed(text, color=51, delay=0.012):
    for ch in text:
        out(c(ch, color), end="")
        time.sleep(delay)
    out()


def header(title):
    out("\033[2J\033[H", end="")
    for i, line in enumerate(BANNER):
        out(rainbow(line, i))
    typed(f"\n  <<< {title} >>>\n", 213)


def matrix_intro():
    width = min(os.get_terminal_size().columns - 1, 70)
    drops = [random.randint(-14, 0) for _ in range(width)]
    out("\033[2J", end="")
    for _ in range(32):
        rows = []
        for y in range(14):
            row = ""
            for x in range(width):
                age = drops[x] - y
                if 0 <= age < 6:
                    color = [231, 120, 46, 40, 34, 22][age]
                    row += c(random.choice(GLYPHS), color)
                else:
                    row += " "
            rows.append(row)
        out("\033[H" + "\n".join(rows))
        drops = [d + 1 if d < 20 else random.randint(-8, 0) for d in drops]
        time.sleep(0.04)


def spinner(message, work):
    """Animate while work() runs in the background. Re-raise its errors."""
    errors = []

    def run():
        try:
            work()
        except (ValueError, OSError) as err:
            errors.append(err)

    thread = threading.Thread(target=run)
    thread.start()
    i = 0
    while thread.is_alive() or i < 15:
        dots = rainbow("=" * (i % 20) + ">", i)
        wheel = "|/-\\"[i % 4]
        out(f"\r  {c(wheel, 226)} {message} {dots}\033[K", end="")
        time.sleep(0.06)
        i += 1
    out()
    if errors:
        raise errors[0]


def key():
    ch = msvcrt.getwch()
    if ch in ("\x00", "\xe0"):
        return {"H": "UP", "P": "DOWN"}.get(msvcrt.getwch(), "")
    if ch == "\x03":
        raise KeyboardInterrupt
    return ch


def read(prompt, hidden=False, on_change=None):
    """Line input. Returns None if Esc is pressed."""
    text = ""
    while True:
        shown = "*" * len(text) if hidden else text
        out(f"\r  {c(prompt, 226)} {shown[-45:]}\033[K", end="")
        if on_change:
            on_change(text)
        ch = key()
        if ch == "\r":
            out()
            return text
        if ch == "\x1b":
            return None
        if ch == "\b":
            text = text[:-1]
        elif len(ch) == 1 and ch.isprintable():
            text += ch


def pause():
    out(c("\n  Press any key to go back...", 244))
    key()


def menu(title, items):
    """Animated menu. Returns the chosen index, or None for Esc."""
    pos, phase = 0, 0
    out("\033[2J", end="")
    while True:
        out("\033[H", end="")
        for i, line in enumerate(BANNER):
            out(rainbow(line, phase + i))
        out("\n  " + rainbow("*~" * 18, phase) + "\n  " + c(title, 213) + "\033[K\n")
        for i, item in enumerate(items):
            if i == pos:
                arrow = [">  ", ">> ", ">>>"][phase % 3]
                out(f"  {c(arrow, 226)} {rainbow(item, phase)}\033[K")
            else:
                out(f"      {c(item, 250)}\033[K")
        out(c("\n  Up/Down + Enter, Esc to go back", 244) + "\033[J")
        phase += 1
        time.sleep(0.09)
        while msvcrt.kbhit():
            ch = key()
            if ch == "UP":
                pos = (pos - 1) % len(items)
            elif ch == "DOWN":
                pos = (pos + 1) % len(items)
            elif ch == "\r":
                return pos
            elif ch == "\x1b":
                return None


