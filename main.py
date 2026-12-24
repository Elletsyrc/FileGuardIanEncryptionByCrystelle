"""File Guard GUI. Run with: py main.py"""
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from encryptor import decrypt_file, encrypt_file
from integrity import check, save_baseline

COLORS = {"CHANGED": "#d35400", "ADDED": "#1e8449",
          "DELETED": "#c0392b", "UNREADABLE": "gray"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Guard")
        self.geometry("640x460")
        self.buttons = []
        self.status = tk.StringVar(value="Ready.")
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Label(self, textvariable=self.status).pack(anchor="w", padx=10, pady=4)

        tab = ttk.Frame(tabs, padding=14)
        tabs.add(tab, text="Integrity checker")
        self.folder = self._picker(tab, "Folder", filedialog.askdirectory)
        self._button(tab, "Save baseline", self._save)
        self._button(tab, "Check for changes", self._check)
        self.report = tk.Text(tab, height=12, state="disabled")
        self.report.pack(fill="both", expand=True, pady=6)
        for tag, color in COLORS.items():
            self.report.tag_config(tag, foreground=color)

        tab = ttk.Frame(tabs, padding=14)
        tabs.add(tab, text="File encryption")
        self.file = self._picker(tab, "File", filedialog.askopenfilename)
        self.password, self.confirm = tk.StringVar(), tk.StringVar()
        entries = []
        for text, var in (("Password (10+ characters)", self.password),
                          ("Confirm password (to encrypt)", self.confirm)):
            ttk.Label(tab, text=text).pack(anchor="w")
            entries.append(ttk.Entry(tab, textvariable=var, show="•"))
            entries[-1].pack(fill="x", pady=4)
        show = tk.BooleanVar()
        ttk.Checkbutton(tab, text="Show password", variable=show, command=lambda: [
            e.config(show="" if show.get() else "•") for e in entries]).pack(anchor="w")
        self._button(tab, "Encrypt file", self._encrypt)
        self._button(tab, "Decrypt file", self._decrypt)

    def _picker(self, parent, label, ask):
        var = tk.StringVar()
        ttk.Label(parent, text=label).pack(anchor="w")
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=4)
        ttk.Entry(row, textvariable=var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Browse",
                   command=lambda: var.set(ask() or var.get())).pack(side="left")
        return var

    def _button(self, parent, text, command):
        button = ttk.Button(parent, text=text, command=command)
        button.pack(anchor="w", pady=3)
        self.buttons.append(button)

    def _run(self, work, done):
        """Run slow work in a thread so the window stays responsive."""
        result = {}

        def job():
            try:
                result["value"] = work()
            except Exception as err:
                result["error"] = err

        def poll():
            if thread.is_alive():
                self.after(100, poll)
                return
            for b in self.buttons:
                b.state(["!disabled"])
            self.status.set("Ready.")
            if "error" in result:
                messagebox.showerror("File Guard", str(result["error"]))
            else:
                done(result["value"])

        for b in self.buttons:
            b.state(["disabled"])
        self.status.set("Working...")
        thread = threading.Thread(target=job, daemon=True)
        thread.start()
        poll()

    def _save(self):
        folder = self.folder.get()
        if messagebox.askyesno("Baseline", "Save a new baseline? It replaces "
                               "any earlier one for this folder."):
            self._run(lambda: save_baseline(folder),
                      lambda msg: messagebox.showinfo("Baseline", msg))

    def _check(self):
        folder = self.folder.get()
        self._run(lambda: check(folder), self._show)

    def _show(self, rows):
        self.report.config(state="normal")
        self.report.delete("1.0", "end")
        if not rows:
            self.report.insert("end", "No changes found.")
        for status, path in rows:
            self.report.insert("end", f"{status:<11} {path}\n", status)
        self.report.config(state="disabled")

    def _encrypt(self):
        if self.password.get() != self.confirm.get():
            messagebox.showerror("File Guard", "The passwords do not match.")
            return
        self._crypt(encrypt_file)

    def _decrypt(self):
        self._crypt(decrypt_file)

    def _crypt(self, action):
        path, password = self.file.get(), self.password.get()

        def done(target):
            self.password.set("")
            self.confirm.set("")
            messagebox.showinfo("Done", f"Created:\n{target}\n\n"
                                "The original file was kept.")

        self._run(lambda: action(path, password), done)


if __name__ == "__main__":
    App().mainloop()
