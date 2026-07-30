import tkinter as tk
from tkinter import ttk
import cv2
import numpy as np
from PIL import Image, ImageTk

# ── Matrix config ──────────────────────────────────────────────────────────────
MATRIX_W = 33
MATRIX_H = 33

# ── Nothing colour palette ─────────────────────────────────────────────────────
BG       = "#000000"
FG       = "#FFFFFF"
DIM      = "#1A1A1A"
ACCENT   = "#00FF41"

# ── Application ────────────────────────────────────────────────────────────────
class DotMatrixMirror:
    def __init__(self, root):
        self.root = root
        self.root.title("DotMatrix Mirror")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.cap = cv2.VideoCapture(0)
        self.running = True

        # ── parameters ──────────────────────────────────────────────────────
        self.led_step  = tk.IntVar(value=20)
        self.led_rad   = tk.IntVar(value=7)
        self.bright    = tk.DoubleVar(value=1.2)
        self.contrast  = tk.DoubleVar(value=1.0)
        self.thresh    = tk.IntVar(value=40)
        self.gap       = tk.IntVar(value=2)

        self._build_ui()
        self._update()

    # ── UI builder ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        outer = tk.Frame(self.root, bg=BG)
        outer.pack(padx=24, pady=24)

        # title
        tk.Label(outer, text="DOTMATRIX MIRROR",
                 font=("Courier", 22, "bold"),
                 bg=BG, fg=FG).pack()

        # separator
        sep = tk.Frame(outer, height=2, bg=ACCENT)
        sep.pack(fill=tk.X, pady=(4, 12))

        # canvas row
        row_top = tk.Frame(outer, bg=BG, highlightthickness=2,
                           highlightbackground=ACCENT)
        row_top.pack()

        self.video_label = tk.Label(row_top, bg=BG, bd=0, highlightthickness=0)
        self.video_label.pack()

        # controls
        ctrl = tk.Frame(outer, bg=BG)
        ctrl.pack(fill=tk.X, pady=(12, 0))

        # ttk style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("N.Horizontal.TScale",
                        background=BG,
                        troughcolor=DIM,
                        slidercolor=ACCENT,
                        sliderlength=16)

        sliders = [
            ("SIZE",   self.led_step, 5,  50,  1),
            ("RADIUS", self.led_rad,  1,  20,  1),
            ("BRIGHT", self.bright,  0.1, 3.0, 0.1),
            ("CNTRST", self.contrast,0.1, 3.0, 0.1),
            ("THRESH", self.thresh,   0,  255, 1),
            ("GAP",    self.gap,      0,  10,  1),
        ]

        for lbl, var, lo, hi, step in sliders:
            row = tk.Frame(ctrl, bg=BG)
            row.pack(fill=tk.X, pady=1)

            tk.Label(row, text=lbl, width=6, anchor=tk.W,
                     font=("Courier", 9),
                     bg=BG, fg=FG).pack(side=tk.LEFT)

            scl = ttk.Scale(row, from_=lo, to=hi, variable=var,
                            orient=tk.HORIZONTAL, length=220,
                            style="N.Horizontal.TScale")
            scl.pack(side=tk.LEFT, padx=8)

            val_lbl = tk.Label(row, width=4, anchor=tk.W,
                               font=("Courier", 9, "bold"),
                               bg=BG, fg=ACCENT)
            val_lbl.pack(side=tk.LEFT)

            def _label(lbl=val_lbl, v=var):
                def _(*_):
                    if isinstance(v.get(), float):
                        lbl.config(text=f"{v.get():.1f}")
                    else:
                        lbl.config(text=str(v.get()))
                return _
            var.trace_add("write", _label())
            _label()()

        # bottom row
        row_bot = tk.Frame(outer, bg=BG)
        row_bot.pack(fill=tk.X, pady=(10, 0))

        self.fps_label = tk.Label(row_bot, text="FPS: --",
                                  font=("Courier", 8),
                                  bg=BG, fg=DIM)
        self.fps_label.pack(side=tk.LEFT)

        tk.Button(row_bot, text="QUIT", command=self._quit,
                  font=("Courier", 9, "bold"),
                  bg=BG, fg=ACCENT, activebackground=ACCENT, activeforeground=BG,
                  bd=1, relief=tk.FLAT, padx=12).pack(side=tk.RIGHT)

    # ── frame processing ───────────────────────────────────────────────────────
    def _process(self):
        ret, frame = self.cap.read()
        if not ret:
            return None

        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        gray = np.clip(
            gray.astype(float) * self.contrast.get(), 0, 255
        ).astype(np.uint8)

        t = self.thresh.get()
        if t > 0:
            _, gray = cv2.threshold(gray, t, 255, cv2.THRESH_BINARY)

        small = cv2.resize(gray, (MATRIX_W, MATRIX_H),
                           interpolation=cv2.INTER_AREA)

        step  = self.led_step.get()
        rad   = self.led_rad.get()
        gap   = self.gap.get()
        b     = self.bright.get()

        # cell = spacing between adjacent circle centres
        cell = step + gap
        pad  = rad + 2  # border so edge circles are never cropped

        w = MATRIX_W * cell + pad * 2
        h = MATRIX_H * cell + pad * 2
        canvas = np.zeros((h, w, 3), dtype=np.uint8)

        for y in range(MATRIX_H):
            for x in range(MATRIX_W):
                v = int(small[y, x] * b)
                if v < 5:
                    continue
                v = min(v, 255)
                cx = pad + x * cell + cell // 2
                cy = pad + y * cell + cell // 2
                cv2.circle(canvas, (cx, cy), rad, (v, v, v), -1, cv2.LINE_AA)

        # scale up for comfortable viewing (keep it pixel-crisp)
        scale = max(1, 800 // max(w, h))
        if scale > 1:
            canvas = cv2.resize(canvas, (w * scale, h * scale),
                                interpolation=cv2.INTER_NEAREST)
        return canvas

    # ── main loop ──────────────────────────────────────────────────────────────
    def _update(self):
        if not self.running:
            return

        frame = self._process()
        if frame is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            imgtk = ImageTk.PhotoImage(img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)

        self.root.after(30, self._update)

    def _quit(self):
        self.running = False
        self.cap.release()
        self.root.destroy()


# ── entry ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = DotMatrixMirror(root)
    root.protocol("WM_DELETE_WINDOW", app._quit)
    root.mainloop()
