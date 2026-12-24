"""File Guard animated CMD version (Windows). Run with: py cli.py"""
import os

from encryptor import decrypt_file, encrypt_file
from fx import c, header, matrix_intro, menu, out, pause, read, spinner, typed
from integrity import check, save_baseline

COLORS = {"CHANGED": 208, "ADDED": 46, "DELETED": 196, "UNREADABLE": 244}


def ask_path(prompt):
    path = read(prompt)
    return path.strip().strip('"') if path else None


def run(message, work):
    result = []
    spinner(message, lambda: result.append(work()))
    return result[0]


def integrity_screen(saving):
    header("SAVE BASELINE" if saving else "CHECK FOR CHANGES")
    folder = ask_path("Folder (drag it here):")
    if folder is None:
        return
    if saving:
        if (read("Replace any old baseline? [y/N]:") or "").lower() != "y":
            return
        typed("  " + run("Hashing", lambda: save_baseline(folder)), 46)
    else:
        rows = run("Scanning", lambda: check(folder))
        for status, path in rows:
            typed(f"  {status:<11} {path}", COLORS[status], 0.003)
        if not rows:
            typed("  No changes found. All clear!", 46, 0.04)


def crypt_screen(encrypting):
    header("ENCRYPT A FILE" if encrypting else "DECRYPT A FILE")
    path = ask_path("File (drag it here):")
    if path is None:
        return
    password = read("Password:", hidden=True)
    if password is None:
        return
    if encrypting and read("Confirm it:", hidden=True) != password:
        raise ValueError("The passwords do not match.")
    action = encrypt_file if encrypting else decrypt_file
    target = run("Encrypting" if encrypting else "Decrypting",
                 lambda: action(path, password))
    typed(f"  Created: {target}", 46)
    out(c("  The original file was kept.", 244))


def main():
    os.system("")  # turns on ANSI colors in cmd
    out("\033[?25l", end="")
    screens = [lambda: integrity_screen(True), lambda: integrity_screen(False),
               lambda: crypt_screen(True), lambda: crypt_screen(False)]
    try:
        matrix_intro()
        while True:
            choice = menu("MAIN MENU", ["Save folder baseline",
                          "Check for changes", "Encrypt a file",
                          "Decrypt a file", "Exit"])
            if choice in (None, 4):
                break
            try:
                screens[choice]()
            except (ValueError, OSError) as err:
                out(c(f"  X {err}", 196))
            pause()
        out("\033[2J\033[H", end="")
        typed("  Stay safe. Goodbye!", 201, 0.04)
    except KeyboardInterrupt:
        out("\033[2J\033[H", end="")
    finally:
        out("\033[0m\033[?25h", end="")


if __name__ == "__main__":
    main()
