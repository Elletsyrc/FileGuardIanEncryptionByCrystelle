"""Save SHA-256 hashes of a folder and report what changed."""
import hashlib
import json
import os
from pathlib import Path

STORE = Path.home() / ".file_guard"


def _baseline_path(folder):
    name = hashlib.sha256(os.path.normcase(folder).encode()).hexdigest()
    return STORE / f"{name}.json"


def _resolve(folder):
    path = Path(folder).expanduser().resolve()
    if not folder or not path.is_dir():
        raise ValueError("Choose an existing folder.")
    return str(path)


def scan(folder):
    """Return ({relative path: hash}, [paths that could not be read])."""
    hashes, unread = {}, []

    def failed(err):
        unread.append(os.path.relpath(err.filename, folder))

    for root, _, files in os.walk(folder, onerror=failed):
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, folder)
            if os.path.islink(full):
                continue
            try:
                digest = hashlib.sha256()
                with open(full, "rb") as f:
                    while chunk := f.read(1 << 20):
                        digest.update(chunk)
                hashes[rel] = digest.hexdigest()
            except OSError:
                unread.append(rel)
    return hashes, unread


def save_baseline(folder):
    folder = _resolve(folder)
    hashes, unread = scan(folder)
    STORE.mkdir(exist_ok=True)
    _baseline_path(folder).write_text(json.dumps(hashes), encoding="utf-8")
    return f"Saved {len(hashes)} file hashes. Unreadable: {len(unread)}."


def check(folder):
    """Return a list of (status, path) rows."""
    folder = _resolve(folder)
    try:
        old = json.loads(_baseline_path(folder).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError("No baseline yet. Save one first.")
    new, unread = scan(folder)

    def hidden(path):
        return any(u == "." or path == u or path.startswith(u + os.sep)
                   for u in unread)

    rows = [("CHANGED", p) for p in sorted(old.keys() & new.keys())
            if old[p] != new[p]]
    rows += [("ADDED", p) for p in sorted(new.keys() - old.keys())]
    rows += [("DELETED", p) for p in sorted(old.keys() - new.keys())
             if not hidden(p)]
    rows += [("UNREADABLE", p) for p in sorted(unread)]
    return rows
