![File Guard](docs/banner.svg)

# File Guard

A Python file integrity checker and file encryption tool, with a desktop window (GUI) and an animated Command Prompt (CMD) version.

## Screenshots

### GUI version

![GUI integrity report](docs/gui.png)

### CMD version

![CMD main menu and change report](docs/cmd.png)

## How it works

![Integrity and encryption steps](docs/how-it-works.svg)

## How the code works

| File | What it does |
|---|---|
| `integrity.py` | Hashes every file in a folder with SHA-256, saves a baseline, then compares later scans with it. |
| `encryptor.py` | Turns your password into a key with scrypt and encrypts files with AES-256-GCM. |
| `main.py` | The GUI, built with Tkinter. |
| `cli.py` | The CMD menus and screens. |
| `fx.py` | Colors, animations and keyboard input for the CMD version. |

## Uses

- Find out which files in a folder were changed, added or deleted.
- Protect private files before storing or sending them.

## Why it was made

To go a step beyond a Caesar cipher, which is easy to break, and learn how real hashing and encryption protect files.

## Setup

Install Python 3.9 or newer, open a terminal in this folder and run:

    py -m pip install -r requirements.txt

On macOS or Linux, create a virtual environment and use `pip` and `python3` (GUI only).

## GUI version

    py main.py

- **Integrity checker:** browse to a folder and click **Save baseline**. Later, click **Check for changes**.
- **File encryption:** browse to a file, type a password of 10+ characters, confirm it and click **Encrypt file**. To decrypt, choose the `.enc` file, type the password and click **Decrypt file**.

## CMD version (Windows only)

    py cli.py

Maximize the window. Use **Up/Down** and **Enter** to choose, **Esc** to go back and **Ctrl+C** to quit. You can drag a file or folder into the window to fill in its path.

## Security notes

- A forgotten password cannot be recovered.
- Originals are kept. Delete them yourself only after you have tested decryption.
- Files up to 500 MB can be encrypted. Existing files are never overwritten.
- Baselines are stored in `.file_guard` in your home folder. Anyone who can edit them can hide changes.
- This is a learning project and has not been security audited.

## Appreciation

To **Crystelle Villanueva**, the creator of this project: thank you for taking the next step from simple ciphers to real encryption. Keep learning and building.

## License

MIT. See `LICENSE`.
