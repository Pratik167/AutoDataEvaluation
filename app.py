import queue
import logging
import shutil
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pipeline import HIDDEN, MODES, codex_cli, detect, load_data, run
import updater


def open_notebook(path):
    code = shutil.which("code.cmd") or shutil.which("code")
    if code:
        subprocess.Popen([code, "--reuse-window", str(path)], creationflags=HIDDEN)
        return
    import webbrowser
    from nbconvert import HTMLExporter

    html, _ = HTMLExporter(sanitize_html=True).from_filename(str(path))
    preview = path.with_suffix(".html")
    preview.write_text(html, encoding="utf-8")
    webbrowser.open(preview.as_uri())


class Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DataNotebook")
        self.geometry("680x470")
        self.minsize(540, 420)
        self.events = queue.Queue()
        self.busy = False
        self.update_ready = None
        self.update_worker = None
        self.protocol("WM_DELETE_WINDOW", self.close)
        if updater.installed():
            self.title(f"DataNotebook {updater.current_version()}")
            self.after(100, self.check_updates)
        self.source = None
        self.status = tk.StringVar(value="Choose a CSV or Excel workbook to begin.")
        panel = ttk.Frame(self, padding=22)
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(1, weight=1)
        panel.rowconfigure(5, weight=1)
        ttk.Label(panel, text="DataNotebook", font=("Segoe UI", 19, "bold")).grid(
            row=0, columnspan=2, sticky="w", pady=(0, 16))
        self.login = ttk.Button(panel, text="Sign in to Codex", command=self.sign_in)
        self.login.grid(row=0, column=1, sticky="e", pady=(0, 16))
        self.browse = ttk.Button(panel, text="Choose file…", command=self.choose)
        self.browse.grid(row=1, sticky="w")
        self.filename = ttk.Label(panel, anchor="w", width=1)
        self.filename.grid(row=1, column=1, sticky="ew", padx=12)
        self.target = ttk.Combobox(panel, state="readonly")
        self.mode = ttk.Combobox(panel, state="readonly", values=MODES)
        for row, label, field in [(2, "Target column", self.target), (3, "Analysis", self.mode)]:
            ttk.Label(panel, text=label).grid(row=row, sticky="w")
            field.grid(row=row, column=1, sticky="ew", padx=12, pady=6)
        self.target.bind("<<ComboboxSelected>>", self.autodetect)
        ttk.Label(panel, text="Questions (optional)").grid(row=4, sticky="w", pady=(14, 6))
        self.questions = tk.Text(panel, height=4, wrap="word", font=("Segoe UI", 11),
                                 padx=8, pady=6, undo=True)
        self.questions.grid(row=5, columnspan=2, sticky="nsew")
        self.start = ttk.Button(panel, text="Create notebook", command=self.generate, state="disabled")
        self.start.grid(row=6, column=1, sticky="e", pady=14)
        ttk.Label(panel, textvariable=self.status, wraplength=500).grid(
            row=7, columnspan=2, sticky="w")
        self.after(100, self.poll)

    def check_updates(self):
        def worker():
            try:
                self.update_ready = updater.check()
                if self.update_ready:
                    self.events.put(self.update_ready)
            except Exception:
                logging.exception("Automatic update check failed")

        self.update_worker = threading.Thread(target=worker)
        self.update_worker.start()
        self.after(updater.INTERVAL, self.check_updates)

    def close(self):
        if self.busy:
            messagebox.showinfo("DataNotebook", "Wait for the notebook to finish before closing.")
            return
        if self.update_worker:
            # Let an in-progress download finish without keeping the window open.
            self.withdraw()
            if self.update_worker.is_alive():
                self.after(250, self.close)
                return
            if self.update_ready:
                try:
                    updater.install_on_exit(self.update_ready)
                except (OSError, ValueError):
                    logging.exception("Could not launch update")
        self.destroy()

    def sign_in(self):
        self.login.config(state="disabled")
        self.status.set("Complete Codex sign-in in your browser…")

        def worker():
            try:
                result = subprocess.run([codex_cli(), "login"], creationflags=HIDDEN,
                                        capture_output=True, timeout=300)
                if result.returncode:
                    raise RuntimeError(result.stderr.decode(errors="replace"))
                self.events.put("Signed in to Codex.")
            except Exception as error:
                self.events.put(error)
            finally:
                self.events.put(None)

        threading.Thread(target=worker, daemon=True).start()

    def choose(self):
        name = filedialog.askopenfilename(filetypes=[("Data files", "*.csv *.xlsx *.xls *.xlsm")])
        if not name:
            return
        try:
            frame = load_data(Path(name))
            if frame.empty:
                raise ValueError("This file has no data rows.")
        except Exception as error:
            messagebox.showerror("Unable to load file", str(error))
            return
        self.source = Path(name)
        self.frame = frame
        self.filename.config(text=self.source.name)
        self.target.config(values=["(No target)", *map(str, frame.columns)])
        self.target.current(0)
        self.autodetect()
        self.start.config(state="normal")

    def selected(self):
        index = self.target.current()
        return self.frame.columns[index - 1] if index > 0 else None

    def autodetect(self, event=None):
        self.mode.set(detect(self.frame, self.selected()))
        self.status.set(f"{len(self.frame):,} rows · {len(self.frame.columns)} columns · "
                        f"{self.frame.isna().sum().sum():,} missing values")

    def generate(self):
        self.busy = True
        args = (self.source, self.selected(), self.mode.get(),
                self.questions.get("1.0", "end-1c").strip())
        for widget in (self.start, self.browse, self.target, self.mode, self.questions):
            widget.config(state="disabled")
        self.status.set("Preparing data…")

        def worker():
            try:
                path = run(*args, status=self.events.put)
                open_notebook(path)
                self.events.put(path)
            except Exception as error:
                self.events.put(error)

        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        while not self.events.empty():
            event = self.events.get_nowait()
            if isinstance(event, tuple):
                self.update_ready = event
                self.title("DataNotebook — update ready to install on exit")
                continue
            if event is None:
                self.login.config(state="normal")
                continue
            if isinstance(event, str):
                self.status.set(event)
                continue
            self.busy = False
            for widget in (self.start, self.browse, self.questions):
                widget.config(state="normal")
            if self.source is None:
                self.start.config(state="disabled")
            for widget in (self.mode, self.target):
                widget.config(state="readonly")
            if isinstance(event, Exception):
                self.status.set("Run failed. See outputs for details.")
                messagebox.showerror("DataNotebook", str(event)[-4000:])
            else:
                self.status.set(f"Saved {event}")
        self.after(100, self.poll)


if __name__ == "__main__":
    if updater.installed() and not updater.register_instance():
        messagebox.showinfo("DataNotebook", "An update is installing. Open DataNotebook again shortly.")
        raise SystemExit
    Window().mainloop()
