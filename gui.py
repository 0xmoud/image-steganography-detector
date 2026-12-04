"""Desktop window for the LSB steganography detector (Tkinter).

Run:  python gui.py            (then choose a PNG and press Analyze)
      python gui.py image.png  (pre-selects an image)

The result is a set of hints, not proof. The tool only knows simple LSB
replacement and can be wrong in both directions.
"""
import base64
import queue
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import detector as det
import extractor
from image_utils import (
    ImageLoadError,
    figure_png_bytes,
    histogram_figure,
    load_png,
    lsb_figure,
)

PLOT_KINDS = {"LSB planes": lsb_figure, "Value histograms": histogram_figure}

NORMAL_BG, SUSPICIOUS_BG, IDLE_BG = "#1b6e3a", "#b42318", "#4b5563"


def indicator_rows(result):
    """Turn a detector result into table rows: (indicator, value, rule, triggered)."""
    ind = result["indicators"]

    def num(v):
        return "n/a" if v is None else f"{v:+.3f}"

    rows = []
    for ch in "RGB":
        v = ind["rs_whole"][ch]
        rows.append((f"RS whole image ({ch})", num(v), f"above {det.RS_WHOLE_MIN}",
                     v is not None and v > det.RS_WHOLE_MIN))
    for ch in "RGB":
        v = ind["rs_head_excess"][ch]
        rows.append((f"RS start of image ({ch})", num(v), f"above {det.RS_HEAD_EXCESS_MIN}",
                     v is not None and v > det.RS_HEAD_EXCESS_MIN))
    for ch in "RGB":
        r = ind["local_check"][ch]
        rest = "n/a" if r["tail_random"] is None else f"{r['tail_random']:.2f}"
        rows.append((f"Random-looking start ({ch})",
                     f"{r['head_windows']} windows, rest {rest}",
                     f"{det.MIN_HEAD_WINDOWS}+ windows, rest under {det.TAIL_RANDOM_MAX}",
                     r["flag"]))
    ratio, pair = ind["avg_lsb_ratio"], ind["avg_pair_difference"]
    rows.append(("LSB ratio (average)", f"{ratio:.3f}",
                 f"within {det.RATIO_TOLERANCE} of 0.5 (+ next row)",
                 abs(ratio - 0.5) <= det.RATIO_TOLERANCE))
    rows.append(("Pair difference (average)", f"{pair:.3f}",
                 f"at most {det.PAIR_DIFF_MAX} (+ row above)", pair <= det.PAIR_DIFF_MAX))
    return rows


class App:
    EXTRACT_HINT = ("Analyze an image first, then press the button.\n\n"
                    "This only reads text hidden with simple sequential LSB embedding "
                    "(like the test encoder). It cannot read data hidden at random "
                    "positions, with a password, or by other tools.")

    def __init__(self, root, use_dialogs=True):
        self.root = root
        self.use_dialogs = use_dialogs
        self.path = None
        self.rgb = None
        self.busy = False
        self._photo = None
        self._queue = queue.Queue()

        root.title("Image Steganography Detector")
        root.geometry("980x800")
        root.minsize(900, 700)
        root.columnconfigure(0, weight=1)

        # --- top bar: choose file + analyze ---
        top = ttk.Frame(root, padding=(12, 12, 12, 6))
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(1, weight=1)
        self.choose_btn = ttk.Button(top, text="Choose PNG image...", command=self.choose_file)
        self.choose_btn.grid(row=0, column=0)
        self.path_var = tk.StringVar(value="No image selected")
        ttk.Label(top, textvariable=self.path_var, anchor="w").grid(row=0, column=1, sticky="ew", padx=10)
        self.analyze_btn = ttk.Button(top, text="Analyze", command=self.analyze, state="disabled")
        self.analyze_btn.grid(row=0, column=2)

        # --- verdict banner ---
        self.verdict_var = tk.StringVar(value="Choose a PNG image and press Analyze")
        # a bigger bold copy of the system font (a plain tuple would not use it)
        self.big_font = tkfont.nametofont("TkDefaultFont").copy()
        self.big_font.configure(size=16, weight="bold")
        self.verdict = tk.Label(root, textvariable=self.verdict_var, bg=IDLE_BG, fg="white",
                                font=self.big_font, pady=10)
        self.verdict.grid(row=1, column=0, sticky="ew", padx=12, pady=6)

        # --- indicators table + explanation ---
        mid = ttk.Frame(root, padding=(12, 0))
        mid.grid(row=2, column=0, sticky="nsew")
        mid.columnconfigure(0, weight=3)
        mid.columnconfigure(1, weight=2)
        root.rowconfigure(2, weight=1)

        cols = ("indicator", "value", "rule", "hit")
        self.table = ttk.Treeview(mid, columns=cols, show="headings", height=11)
        for col, text, width in (("indicator", "Indicator", 190), ("value", "Value", 130),
                                 ("rule", "Triggers when", 200), ("hit", "Triggered", 70)):
            self.table.heading(col, text=text)
            self.table.column(col, width=width, anchor="w")
        self.table.tag_configure("hit", background="#fde8e8")
        self.table.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        mid.rowconfigure(0, weight=1)

        # right side: two tabs ("Why this verdict" and "Extract text")
        self.tabs = tabs = ttk.Notebook(mid)
        tabs.grid(row=0, column=1, sticky="nsew")
        body_font = tkfont.nametofont("TkDefaultFont")

        why_tab = ttk.Frame(tabs)
        tabs.add(why_tab, text="Why this verdict")
        self.reasons = tk.Text(why_tab, width=40, height=10, wrap="word", state="disabled",
                               font=body_font, padx=8, pady=6, relief="flat")
        self.reasons.pack(fill="both", expand=True)

        extract_tab = ttk.Frame(tabs)
        tabs.add(extract_tab, text="Extract text")
        self.extract_btn = ttk.Button(extract_tab, text="Try to extract hidden text",
                                      command=self.extract, state="disabled")
        self.extract_btn.pack(anchor="w", padx=8, pady=(8, 4))
        self.extract_out = tk.Text(extract_tab, width=40, height=8, wrap="word", state="disabled",
                                   font=body_font, padx=8, pady=6, relief="flat")
        self.extract_out.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        self._set_text(self.extract_out, self.EXTRACT_HINT)

        # --- plot ---
        plot_bar = ttk.Frame(root, padding=(12, 8, 12, 0))
        plot_bar.grid(row=3, column=0, sticky="ew")
        ttk.Label(plot_bar, text="Plot:").pack(side="left")
        self.kind_var = tk.StringVar(value="LSB planes")
        for kind in PLOT_KINDS:
            ttk.Radiobutton(plot_bar, text=kind, value=kind, variable=self.kind_var,
                            command=self.refresh_plot).pack(side="left", padx=8)
        self.plot_label = ttk.Label(root, anchor="center")
        self.plot_label.grid(row=4, column=0, pady=4)

        # --- status bar ---
        status = ttk.Frame(root, padding=(12, 4, 12, 10))
        status.grid(row=5, column=0, sticky="ew")
        status.columnconfigure(0, weight=1)
        self.status_var = tk.StringVar(value="Ready.")
        self.status = tk.Label(status, textvariable=self.status_var, anchor="w", justify="left",
                               wraplength=880)
        self.status.grid(row=0, column=0, sticky="ew")
        self.progress = ttk.Progressbar(status, mode="indeterminate", length=120)
        ttk.Label(root, text="Hints only, not proof: the tool detects simple LSB hiding in PNG "
                             "images and can miss data or raise false alarms.",
                  foreground="#555555", padding=(12, 0, 12, 8)).grid(row=6, column=0, sticky="w")

    # ---------- actions ----------
    def choose_file(self):
        path = filedialog.askopenfilename(
            title="Choose a PNG image",
            filetypes=[("PNG images", "*.png"), ("All files", "*.*")],
        )
        if path:
            self.set_path(path)

    def set_path(self, path):
        self.path = path
        self.path_var.set(path)
        self.analyze_btn.config(state="normal")
        self.set_status("Image selected. Press Analyze.")

    def analyze(self):
        if self.busy or not self.path:
            return
        self._set_busy(True)
        self.set_status("Analyzing...")
        threading.Thread(target=self._work, args=(self.path, self.kind_var.get()), daemon=True).start()
        self.root.after(100, self._poll)

    def extract(self):
        """Look for readable text hidden with simple sequential LSB embedding."""
        if self.rgb is None or self.busy:
            return
        found = extractor.try_extract(self.rgb)
        if not found:
            text = ("No readable text found with the simple methods "
                    "(sequential LSB in red, green, blue or a mix).\n\n"
                    "This does NOT mean nothing is hidden: the data may be at random "
                    "positions, encrypted, compressed, protected by a password, or "
                    "hidden by another tool.")
        else:
            parts = []
            for c in found:
                shown = c["text"] if len(c["text"]) <= 2000 else c["text"][:2000] + " [...]"
                parts.append(f"Readable text found (channels {c['channels']}, "
                             f"{len(c['text'])} characters):\n\n{shown}")
            text = "\n\n---\n\n".join(parts)
        self._set_text(self.extract_out, text)

    @staticmethod
    def _set_text(widget, text):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", text)
        widget.config(state="disabled")

    def refresh_plot(self):
        if self.rgb is not None and not self.busy:
            self._show_plot(figure_png_bytes(PLOT_KINDS[self.kind_var.get()](self.rgb, Path(self.path).name)))

    # ---------- background work ----------
    def _work(self, path, kind):
        """Runs in a worker thread: never touches Tk widgets."""
        try:
            rgb = load_png(path)
            result = det.analyze_image(rgb)
            png = figure_png_bytes(PLOT_KINDS[kind](rgb, Path(path).name))
            self._queue.put(("ok", rgb, result, png))
        except ImageLoadError as err:
            self._queue.put(("error", str(err)))
        except Exception as err:  # keep the window alive on anything unexpected
            self._queue.put(("error", f"Unexpected error: {err}"))

    def _poll(self):
        try:
            msg = self._queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self._poll)
            return
        self._set_busy(False)
        if msg[0] == "ok":
            _, self.rgb, result, png = msg
            self.show_result(result, png)
        else:
            self.show_error(msg[1])

    # ---------- showing things ----------
    def show_result(self, result, png):
        suspicious = result["verdict"].startswith("Potentially")
        self.verdict_var.set(f"{result['verdict']}   (score {result['score']}/{result['max_score']})")
        self.verdict.config(bg=SUSPICIOUS_BG if suspicious else NORMAL_BG)

        self.table.delete(*self.table.get_children())
        for name, value, rule, hit in indicator_rows(result):
            self.table.insert("", "end", values=(name, value, rule, "Yes" if hit else "No"),
                              tags=("hit",) if hit else ())

        self.reasons.config(state="normal")
        self.reasons.delete("1.0", "end")
        self.reasons.insert("end", "Why this verdict:\n\n")
        for reason in result["reasons"]:
            self.reasons.insert("end", f"- {reason}\n\n")
        self.reasons.config(state="disabled")

        self._show_plot(png)
        self.extract_btn.config(state="normal")
        self._set_text(self.extract_out, "Press the button to look for readable text.\n\n"
                                         + self.EXTRACT_HINT)
        self.set_status(f"Done: {Path(self.path).name}")

    def show_error(self, message):
        self.rgb = None
        self.verdict_var.set("Could not analyze this file")
        self.verdict.config(bg=IDLE_BG)
        self.table.delete(*self.table.get_children())
        self.reasons.config(state="normal")
        self.reasons.delete("1.0", "end")
        self.reasons.config(state="disabled")
        self.plot_label.config(image="")
        self._photo = None
        self.extract_btn.config(state="disabled")
        self._set_text(self.extract_out, self.EXTRACT_HINT)
        self.set_status(message, error=True)
        if self.use_dialogs:
            messagebox.showerror("Cannot analyze this file", message)

    def _show_plot(self, png_bytes):
        self._photo = tk.PhotoImage(data=base64.b64encode(png_bytes).decode("ascii"))
        self.plot_label.config(image=self._photo)

    def set_status(self, text, error=False):
        self.status_var.set(text)
        self.status.config(fg="#b42318" if error else "#222222")

    def _set_busy(self, busy):
        self.busy = busy
        state = "disabled" if busy else "normal"
        self.choose_btn.config(state=state)
        self.analyze_btn.config(state=state if self.path else "disabled")
        if busy:
            self.extract_btn.config(state="disabled")
        elif self.rgb is not None:
            self.extract_btn.config(state="normal")
        if busy:
            self.progress.grid(row=0, column=1, padx=(10, 0))
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.grid_remove()


def main(path=None):
    root = tk.Tk()
    app = App(root)
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    if path:
        app.set_path(path)
    root.mainloop()


if __name__ == "__main__":
    main()
