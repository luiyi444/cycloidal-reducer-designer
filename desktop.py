"""Tkinter interface of the cycloidal reducer calculator.

One window: parameters on the left (mode, ratio, envelope, advanced
overrides), results on the right (kinematics line, per-condition verdicts,
guidance, alternatives, schematic, CAD exports). Everything recalculates
as you type; the EN/ES pill in the header switches the whole window
without touching what you typed. Standard library only.
"""
from __future__ import annotations

import math
import sys
import tkinter as tk
from tkinter import filedialog

import cycloid
import dxf
import fusion_export
import i18n
import inventor_export
import rv

BG = "#FFF8F3"
HEADER_FROM = "#F2A03D"
HEADER_MID = "#E4572E"
HEADER_TO = "#6B2D5B"
TEXT = "#3A2230"
ACCENT = "#B23A6F"
CARD = "#FFFFFF"
GOOD = "#2E7D32"
BAD = "#C62828"
CANVAS = 460


def _rgb(hexcolor):
    hexcolor = hexcolor.lstrip("#")
    return tuple(int(hexcolor[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _mix(a, b, t):
    ca, cb = _rgb(a), _rgb(b)
    return _hex(tuple(round(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)))


def enable_dpi_awareness():
    """Per-monitor DPI awareness on Windows, before any window exists.

    Without it the system renders the app at a virtual size and stretches
    it, blurring every label on a scaled display. Guarded: non-Windows and
    very old Windows keep their defaults.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        enable_dpi_awareness()
        super().__init__()
        self._lang = i18n.DEFAULT
        self._design = None
        self.title(i18n.t("app_title", self._lang))
        self.configure(bg=BG)
        self._build_header()
        self._build_body()
        self._relabel()
        self.recalculate()
        self.update_idletasks()
        self.minsize(max(980, self.winfo_reqwidth()),
                     max(640, self.winfo_reqheight()))

    # ------------------------------------------------------------ construction
    def _build_header(self):
        self.header = tk.Canvas(self, height=64, highlightthickness=0)
        self.header.pack(fill="x")
        for x in range(0, 1400, 4):
            t = min(1.0, x / 1400.0)
            color = _mix(HEADER_FROM, HEADER_MID, t * 2) if t < 0.5 \
                else _mix(HEADER_MID, HEADER_TO, t * 2 - 1)
            self.header.create_rectangle(x, 0, x + 4, 64, outline="", fill=color)
        self.title_id = self.header.create_text(20, 32, anchor="w",
                                                fill="white", font=(
                                                    "Segoe UI", 17, "bold"))
        self._pill_bg = _mix(HEADER_MID, HEADER_TO, 0.8)
        self._pill_active = HEADER_MID
        self.lang_en = tk.Button(self.header, text="EN", bd=0, font=(
            "Segoe UI", 10, "bold"), fg="white", bg=self._pill_bg,
            activebackground=self._pill_bg,
            command=lambda: self.set_language("en"))
        self.lang_es = tk.Button(self.header, text="ES", bd=0, font=(
            "Segoe UI", 10, "bold"), fg="white", bg=self._pill_bg,
            activebackground=self._pill_bg,
            command=lambda: self.set_language("es"))
        self.header.create_window(1250, 20, window=self.lang_en)
        self.header.create_window(1290, 20, window=self.lang_es)

    def _field(self, parent, row, key, width=10):
        label = tk.Label(parent, bg=CARD, fg=TEXT, anchor="w",
                         font=("Segoe UI", 10))
        label.grid(row=row, column=0, sticky="w", pady=2)
        var = tk.StringVar(value="")
        entry = tk.Entry(parent, textvariable=var, width=width,
                         font=("Segoe UI", 10), justify="right")
        entry.grid(row=row, column=1, sticky="e", pady=2)
        entry.bind("<KeyRelease>", lambda _e: self.recalculate())
        setattr(self, key + "_label", label)
        setattr(self, key + "_var", var)
        setattr(self, key + "_entry", entry)
        return entry

    def _build_body(self):
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=CARD, padx=12, pady=10)
        left.grid(row=0, column=0, sticky="nsw", padx=(10, 4), pady=10)
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(4, 10), pady=10)
        body.columnconfigure(1, weight=1)

        self.mode_var = tk.StringVar(value="cycloid")
        self.mode_cycloid_rb = tk.Radiobutton(
            left, value="cycloid", variable=self.mode_var, bg=CARD, fg=TEXT,
            command=self.recalculate, font=("Segoe UI", 10))
        self.mode_rv_rb = tk.Radiobutton(
            left, value="rv", variable=self.mode_var, bg=CARD, fg=TEXT,
            command=self.recalculate, font=("Segoe UI", 10))
        self.mode_cycloid_rb.grid(row=0, column=0, columnspan=2, sticky="w")
        self.mode_rv_rb.grid(row=1, column=0, columnspan=2, sticky="w")

        self._field(left, 2, "ratio").insert(0, "25")
        self._field(left, 3, "dmax").insert(0, "120")

        self.adv_title = tk.Label(left, bg=CARD, fg=ACCENT,
                                  font=("Segoe UI", 10, "bold"))
        self.adv_title.grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self._field(left, 5, "roller")
        self._field(left, 6, "ecc")
        self._field(left, 7, "rim")
        self._field(left, 8, "zout")
        self._field(left, 9, "rd")
        self._field(left, 10, "rpin")
        self._field(left, 11, "tol").insert(0, "5")
        self._field(left, 12, "nalt").insert(0, "3")

        self.kin_label = tk.Label(right, bg=BG, fg=TEXT, anchor="w", wraplength=620,
                                  font=("Segoe UI", 10, "bold"))
        self.kin_label.pack(fill="x")
        self.checks_title = tk.Label(right, bg=BG, fg=ACCENT,
                                     font=("Segoe UI", 11, "bold"))
        self.checks_title.pack(fill="x", pady=(8, 2))
        self.checks_frame = tk.Frame(right, bg=BG)
        self.checks_frame.pack(fill="x")
        self.guidance_frame = tk.Frame(right, bg=BG)
        self.guidance_frame.pack(fill="x")
        self.alts_title = tk.Label(right, bg=BG, fg=ACCENT,
                                   font=("Segoe UI", 11, "bold"))
        self.alts_title.pack(fill="x", pady=(8, 2))
        self.alts_frame = tk.Frame(right, bg=BG)
        self.alts_frame.pack(fill="x")

        canvas_frame = tk.Frame(right, bg=BG)
        canvas_frame.pack(fill="x", pady=(8, 0))
        self.schematic = tk.Canvas(canvas_frame, width=CANVAS, height=CANVAS,
                                   bg=CARD, highlightthickness=1,
                                   highlightbackground="#E8D9CF")
        self.schematic.pack(side="left")
        self.legend_frame = tk.Frame(canvas_frame, bg=BG)
        self.legend_frame.pack(side="left", anchor="n", padx=(10, 0))
        self.legend_labels = []
        for key in ("legend_profile", "legend_rollers", "legend_envelope",
                    "legend_output"):
            lbl = tk.Label(self.legend_frame, bg=BG, fg=TEXT, anchor="w",
                           font=("Segoe UI", 9))
            lbl.pack(anchor="w")
            self.legend_labels.append(lbl)

        export_frame = tk.Frame(left, bg=CARD)
        export_frame.grid(row=13, column=0, columnspan=2, sticky="we", pady=(12, 0))
        self.btn_dxf = tk.Button(export_frame, command=self._ask_dxf,
                                 font=("Segoe UI", 10))
        self.btn_fusion = tk.Button(export_frame, command=self._ask_fusion,
                                    font=("Segoe UI", 10))
        self.btn_inventor = tk.Button(export_frame, command=self._ask_inventor,
                                      font=("Segoe UI", 10))
        self.btn_dxf.pack(fill="x", pady=2)
        self.btn_fusion.pack(fill="x", pady=2)
        self.btn_inventor.pack(fill="x", pady=2)

        self.status_label = tk.Label(self, bg=BG, fg=GOOD, anchor="w",
                                     font=("Segoe UI", 10))
        self.status_label.pack(fill="x", padx=12, pady=(0, 8))

    # ------------------------------------------------------------ helpers
    def set_language(self, lang):
        """Switch every sentence, keeping the typed inputs."""
        self._lang = lang if lang in i18n.available_languages() else i18n.DEFAULT
        self._relabel()
        self.recalculate()

    def set_mode(self, mode):
        self.mode_var.set("rv" if mode == "rv" else "cycloid")

    def set_advanced_roller(self, text):
        self.roller_var.set(text)

    def current_design(self):
        return self._design

    def _relabel(self):
        self.title(i18n.t("app_title", self._lang))
        self.header.itemconfig(self.title_id,
                               text=i18n.t("app_title", self._lang))
        self.lang_en.config(bg=self._pill_active if self._lang == "en"
                            else self._pill_bg)
        self.lang_es.config(bg=self._pill_active if self._lang == "es"
                            else self._pill_bg)
        self.mode_cycloid_rb.config(text=i18n.t("mode_cycloid", self._lang))
        self.mode_rv_rb.config(text=i18n.t("mode_rv", self._lang))
        for key, i18n_key in (
                ("ratio", "field_ratio"), ("dmax", "field_d_max"),
                ("roller", "field_roller_r"), ("ecc", "field_ecc"),
                ("rim", "field_rim"), ("zout", "field_z_out"),
                ("rd", "field_rd"), ("rpin", "field_r_pin"),
                ("tol", "field_tolerance"), ("nalt", "field_n_alt")):
            getattr(self, key + "_label").config(
                text=i18n.t(i18n_key, self._lang))
        self.adv_title.config(text=i18n.t("section_advanced", self._lang))
        self.checks_title.config(text=i18n.t("section_checks", self._lang))
        self.alts_title.config(text=i18n.t("section_alternatives", self._lang))
        self.btn_dxf.config(text=i18n.t("export_dxf", self._lang))
        self.btn_fusion.config(text=i18n.t("export_fusion", self._lang))
        self.btn_inventor.config(text=i18n.t("export_inventor", self._lang))
        for lbl, key in zip(self.legend_labels,
                            ("legend_profile", "legend_rollers",
                             "legend_envelope", "legend_output")):
            lbl.config(text=i18n.t(key, self._lang))

    @staticmethod
    def _opt(var):
        text = var.get().strip()
        return cycloid.parse_number(text) if text else None

    # ------------------------------------------------------------ solve + render
    def recalculate(self):
        """Re-solve from the current inputs; errors land in the status bar."""
        try:
            i = cycloid.parse_number(self.ratio_var.get())
            d_max = cycloid.parse_number(self.dmax_var.get())
            tol_text = self.tol_var.get().strip()
            tol = cycloid.parse_number(tol_text) if tol_text else 5.0
            nalt_text = self.nalt_var.get().strip()
            n_alt = int(cycloid.parse_number(nalt_text)) if nalt_text else 3
            if self.mode_var.get() == "rv":
                design = rv.solve_rv(i, d_max, tolerance_pct=tol,
                                     language=self._lang)
            else:
                design = cycloid.solve_single(
                    i, d_max, Rr=self._opt(self.roller_var),
                    e=self._opt(self.ecc_var), t_rim=self._opt(self.rim_var),
                    Z_out=self._opt(self.zout_var), Rd=self._opt(self.rd_var),
                    r_pin=self._opt(self.rpin_var), tolerance_pct=tol,
                    n_alt=n_alt, language=self._lang)
        except ValueError as exc:
            self.status_label.config(
                text=i18n.t("error_input", self._lang, detail=str(exc)),
                fg=BAD)
            return
        self._design = design
        self._render(design)

    def _render(self, design):
        self.kin_label.config(text=cycloid.kinematics_line(design, self._lang))
        self._render_checks(design)
        self._render_alternatives(design)
        self._draw_schematic(design)
        if design.feasible:
            self.status_label.config(
                text=i18n.t("status_ok", self._lang, dev=design.dev_pct),
                fg=GOOD)
        else:
            self.status_label.config(
                text=i18n.t("status_infeasible", self._lang), fg=BAD)

    def _render_checks(self, design):
        for child in self.checks_frame.winfo_children():
            child.destroy()
        for child in self.guidance_frame.winfo_children():
            child.destroy()
        for check in design.checks:
            row = tk.Frame(self.checks_frame, bg=BG)
            row.pack(fill="x")
            chip = tk.Label(row, width=7, font=("Segoe UI", 9, "bold"),
                            fg="white", bg=GOOD if check.passed else BAD)
            chip.config(text=i18n.t("check_pass" if check.passed
                                    else "check_fail", self._lang))
            chip.pack(side="left")
            name = tk.Label(row, bg=BG, fg=TEXT, anchor="w",
                            font=("Segoe UI", 10))
            name.config(text=i18n.t("check_" + check.key, self._lang))
            name.pack(side="left", padx=(8, 4))
            numbers = "  ".join(
                "{} = {:.2f}".format(k, v) if isinstance(v, (int, float))
                else "{} = {}".format(k, v)
                for k, v in check.values.items())
            numbers_lbl = tk.Label(row, bg=BG, fg="#7A6A72", anchor="w",
                                   font=("Segoe UI", 9))
            numbers_lbl.config(text=numbers)
            numbers_lbl.pack(side="left")
        for entry in design.guidance:
            sentence = tk.Label(self.guidance_frame, bg=BG, fg=BAD, anchor="w",
                                wraplength=620, justify="left",
                                font=("Segoe UI", 9))
            sentence.config(text="→ " + i18n.t(entry["key"], self._lang,
                                               **entry["values"]))
            sentence.pack(fill="x")

    def _render_alternatives(self, design):
        for child in self.alts_frame.winfo_children():
            child.destroy()
        if not design.alternatives:
            none_lbl = tk.Label(self.alts_frame, bg=BG, fg="#7A6A72",
                                anchor="w", font=("Segoe UI", 9))
            none_lbl.config(text=i18n.t("alt_none", self._lang))
            none_lbl.pack(fill="x")
            return
        for alt in design.alternatives:
            state = i18n.t("check_pass" if alt["failed"] is None
                           else "check_fail", self._lang)
            row_lbl = tk.Label(self.alts_frame, bg=BG, fg=TEXT, anchor="w",
                               font=("Segoe UI", 9))
            row_lbl.config(text=i18n.t("alt_row", self._lang, zc=alt["Zc"],
                                       dev="{:.2f}".format(alt["dev_pct"]),
                                       state=state))
            row_lbl.pack(fill="x")

    def _draw_schematic(self, design):
        c = self.schematic
        c.delete("all")
        cx = cy = CANVAS / 2.0
        scale = (CANVAS / 2.0 - 14) / (design.D_max / 2.0)

        def xy(x, y):
            return (cx + x * scale, cy - y * scale)

        def circle(x, y, r, **kw):
            px, py = xy(x, y)
            pr = r * scale
            return c.create_oval(px - pr, py - pr, px + pr, py + pr, **kw)

        circle(0, 0, design.D_max / 2.0, outline="#C9B8A8", width=1,
               tag="envelope")
        for k in range(72):                      # ground hatch: fixed ring
            a = 2.0 * math.pi * k / 72.0
            x1, y1 = xy((design.D_max / 2.0) * math.cos(a),
                        (design.D_max / 2.0) * math.sin(a))
            x2, y2 = xy((design.D_max / 2.0 + 4.0 / scale) * math.cos(a + 0.05),
                        (design.D_max / 2.0 + 4.0 / scale) * math.sin(a + 0.05))
            c.create_line(x1, y1, x2, y2, fill="#C9B8A8", tag="hatch")
        circle(0, 0, design.R, outline="#B9A79B", dash=(4, 3), tag="pitch")
        for j in range(design.Zp):
            a = 2.0 * math.pi * j / design.Zp
            circle(design.R * math.cos(a), design.R * math.sin(a),
                   design.Rr, outline=TEXT, width=1, tag="rollers")
        profile = design.profile
        for k in range(len(profile)):
            x1, y1 = xy(*profile[k])
            x2, y2 = xy(*profile[(k + 1) % len(profile)])
            c.create_line(x1, y1, x2, y2, fill=ACCENT, width=2, tag="profile")
        for j in range(design.Z_out):
            a = 2.0 * math.pi * j / design.Z_out
            circle(design.Rd * math.cos(a), design.Rd * math.sin(a),
                   design.hole_r, outline="#4A6FA5", width=1, tag="output")
        circle(0, 0, design.hole_r, outline="#4A6FA5", width=1, tag="output")

    # ------------------------------------------------------------ exports
    def export_dxf(self, path):
        dxf.write_dxf(path, self._design)

    def export_fusion(self, path):
        with open(path, "w", encoding="ascii") as fh:
            fh.write(fusion_export.generate_fusion_script(self._design))

    def export_inventor(self, path):
        with open(path, "w", encoding="ascii") as fh:
            fh.write(inventor_export.generate_inventor_snippet(self._design))

    def _ask_dxf(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".dxf", filetypes=[("DXF", "*.dxf")])
        if path:
            self.export_dxf(path)

    def _ask_fusion(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".py", filetypes=[("Python", "*.py")])
        if path:
            self.export_fusion(path)

    def _ask_inventor(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Text", "*.txt")])
        if path:
            self.export_inventor(path)


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
