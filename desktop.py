"""Tkinter interface of the cycloidal reducer calculator.

One window: parameters on the left (mode, ratio, envelope, advanced
overrides), results on the right (kinematics line, per-condition verdicts,
guidance, alternatives, schematic, CAD exports). Everything recalculates
as you type; the EN/ES pill in the header switches the whole window
without touching what you typed. Standard library only.
"""
from __future__ import annotations

import math
import os
import sys
import tkinter as tk
from tkinter import filedialog

import cycloid
import diagrams
import dxf
import fusion_export
import i18n
import inventor_export
import parts
import theme

CANVAS = 460
GRID_STEP = 8
FIELD_BG = theme.COLORS["field"]

# card name -> i18n key of its title bar, translated on every relabel
CARD_TITLE_KEYS = {
    "params": "section_params",
    "schematic": "section_schematic",
    "results": "section_results",
}

# single source of every schematic element color: the drawing and the
# legend swatches read from here, so name and sample never drift apart
SCHEMATIC_COLORS = {
    "profile": "primary_strong",
    "rollers": "border",
    "envelope": "canvas_ink",
    "output": "primary",
    "pitch": "border",
    "hatch": "canvas_ink",
}

# legend key -> (theme color key, sample style)
LEGEND_SWATCHES = (
    ("legend_profile", "profile", "line"),
    ("legend_rollers", "rollers", "circle"),
    ("legend_envelope", "envelope", "circle"),
    ("legend_output", "output", "circle"),
)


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
        theme.init_fonts()   # resolve serif/mono from installed fonts
        self._lang = i18n.DEFAULT
        self._design = None
        self.title(i18n.t("app_title", self._lang))
        self.configure(bg=theme.COLORS["surface"])
        self._build_header()
        self._build_body()
        self._relabel()
        self.recalculate()
        self.geometry("1280x800")
        self.update_idletasks()
        self._remeasure_window()

    # ------------------------------------------------------------ construction
    def _build_header(self):
        """80s title bar: solid strip, title left, chunky pills right."""
        self.header = tk.Frame(self, height=44,
                               bg=theme.COLORS["primary_strong"])
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.title_label = tk.Label(
            self.header, bg=theme.COLORS["primary_strong"],
            fg=theme.COLORS["surface"], font=theme.serif(13, "bold"))
        self.title_label.pack(side="left", padx=12)
        self.lang_en = tk.Button(
            self.header, text="EN", bd=0, relief="flat",
            font=theme.serif(10, "bold"),
            command=lambda: self.set_language("en"))
        self.lang_es = tk.Button(
            self.header, text="ES", bd=0, relief="flat",
            font=theme.serif(10, "bold"),
            command=lambda: self.set_language("es"))
        self.lang_es.pack(side="right", padx=(0, 10), pady=8)
        self.lang_en.pack(side="right", padx=(0, 4), pady=8)

    def _field(self, parent, row, key, width=9):
        label = tk.Label(parent, bg=theme.COLORS["surface"],
                         fg=theme.COLORS["text"], anchor="w",
                         font=theme.serif(10))
        label.grid(row=row, column=0, sticky="w", pady=3)
        var = tk.StringVar(value="")
        entry = tk.Entry(parent, textvariable=var, width=width,
                         bg=FIELD_BG, fg=theme.COLORS["text"],
                         relief="solid", bd=1, justify="right",
                         insertbackground=theme.COLORS["text"],
                         font=theme.mono(10))
        entry.grid(row=row, column=1, sticky="e", pady=3)
        entry.bind("<KeyRelease>", lambda _e: self.recalculate())
        setattr(self, key + "_label", label)
        setattr(self, key + "_var", var)
        setattr(self, key + "_entry", entry)
        return entry

    def _window_card(self, parent, name, title_key):
        """80s window card: offset shadow, thick border, solid title bar.

        Grid/pack the returned outer frame; the card inside sits 3 px up-
        left so the shadow frame shows on the right and bottom edges.
        inner is the surface frame to fill with content. Registers
        self.cards[name] (the surface card) and self.card_titles[name].
        """
        outer = tk.Frame(parent, bg=theme.COLORS["shadow"])
        card = tk.Frame(outer, bg=theme.COLORS["surface"],
                        highlightthickness=2,
                        highlightbackground=theme.COLORS["border"])
        card.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
        bar = tk.Frame(card, bg=theme.COLORS["primary_strong"])
        bar.pack(fill="x")
        title = tk.Label(bar, text=i18n.t(title_key, self._lang),
                         bg=theme.COLORS["primary_strong"],
                         fg=theme.COLORS["surface"],
                         font=theme.serif(10, "bold"), anchor="w")
        title.pack(fill="x", padx=8, pady=3)
        inner = tk.Frame(card, bg=theme.COLORS["surface"], padx=10, pady=8)
        inner.pack(fill="both", expand=True)
        self.cards[name] = card
        self.card_titles[name] = title
        return outer, inner

    def _build_body(self):
        # status strip claims the bottom edge before the body expands
        self.status_bar = tk.Frame(self, bg=theme.COLORS["surface_muted"])
        self.status_bar.pack(fill="x", side="bottom")
        self.status_chip = tk.Label(self.status_bar, text="", width=2,
                                    bg=theme.COLORS["success"])
        self.status_chip.pack(side="left", padx=(10, 6), pady=4)
        self.status_label = tk.Label(
            self.status_bar, bg=theme.COLORS["surface_muted"],
            fg=theme.COLORS["text"], anchor="w", font=theme.serif(10))
        self.status_label.pack(fill="x", side="left", padx=(0, 10), pady=4)

        body = tk.Frame(self, bg=theme.COLORS["surface"])
        body.pack(fill="both", expand=True)
        self.body = body
        body.columnconfigure(2, weight=1)
        body.rowconfigure(0, weight=1)

        self.cards = {}
        self.card_titles = {}

        params_outer, params_inner = self._window_card(
            body, "params", "section_params")
        params_outer.grid(row=0, column=0, sticky="nsew",
                          padx=(10, 4), pady=10)
        self.params_inner = params_inner
        self._build_params(self._wrap_scrollable(params_inner))

        schema_outer, schema_inner = self._window_card(
            body, "schematic", "section_schematic")
        schema_outer.grid(row=0, column=1, sticky="nsew", padx=4, pady=10)
        self._build_schematic(schema_inner)

        results_outer, results_inner = self._window_card(
            body, "results", "section_results")
        results_outer.grid(row=0, column=2, sticky="nsew",
                           padx=(4, 10), pady=10)
        self.results_inner = results_inner
        self._build_results(results_inner)
        results_inner.bind("<Configure>", self._on_results_resize)

    def _wrap_scrollable(self, parent):
        """Canvas+scrollbar viewport over a stretched inner frame.

        The parameters column holds more fields than a short window
        shows; the canvas scrolls (bar or mouse wheel over it) instead
        of clipping the export buttons at the bottom.
        """
        canvas = tk.Canvas(parent, bg=theme.COLORS["surface"],
                           highlightthickness=0)
        scroll = tk.Scrollbar(parent, orient="vertical",
                              command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        self.params_canvas = canvas
        self.params_scrollbar = scroll
        inner = tk.Frame(canvas, bg=theme.COLORS["surface"])
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda _e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(
            win, width=e.width))

        def _wheel(event):
            canvas.yview_scroll(int(-event.delta / 120), "units")

        canvas.bind("<Enter>",
                    lambda _e: canvas.bind_all("<MouseWheel>", _wheel))
        canvas.bind("<Leave>",
                    lambda _e: canvas.unbind_all("<MouseWheel>"))
        return inner

    def _build_params(self, inner):
        inner.columnconfigure(1, weight=1)
        self.dual_disc_var = tk.BooleanVar(value=False)
        self.dual_disc_cb = tk.Checkbutton(
            inner, variable=self.dual_disc_var,
            command=self._on_dual_disc_toggle,
            bg=theme.COLORS["surface"], fg=theme.COLORS["text"],
            activebackground=theme.COLORS["surface"],
            selectcolor=FIELD_BG, font=theme.serif(10))
        self.dual_disc_cb.grid(row=0, column=0, columnspan=2, sticky="w",
                               pady=(0, 4))

        self._field(inner, 2, "ratio").insert(0, "25")
        self._field(inner, 3, "dmax").insert(0, "120")
        self._field(inner, 4, "scale").insert(0, "1.0")
        # info button at the top of the column, above every field;
        # filled primary chip so it stands out at a glance
        self.info_btn = tk.Button(
            inner, text="i", width=3, height=1,
            bg=theme.COLORS["primary"], fg=theme.COLORS["surface"],
            activebackground=theme.COLORS["primary"],
            activeforeground=theme.COLORS["surface"],
            relief="raised", bd=2, cursor="hand2",
            font=theme.serif(10, "bold"),
            command=self._show_param_info)
        self.info_btn.grid(row=1, column=0, padx=(0, 4), pady=3, sticky="w")
        # live ring size readout: updates with every scale/D_max change
        self.ring_label = tk.Label(
            inner, bg=theme.COLORS["surface"],
            fg=theme.COLORS["primary_strong"], anchor="w",
            font=theme.serif(9, "bold"))
        self.ring_label.grid(row=5, column=0, columnspan=2,
                             sticky="w", pady=(2, 0))

        self.adv_title = tk.Label(inner, bg=theme.COLORS["surface"],
                                  fg=theme.COLORS["primary_strong"],
                                  font=theme.serif(10, "bold"))
        self.adv_title.grid(row=6, column=0, columnspan=2,
                            sticky="w", pady=(10, 0))
        self._field(inner, 7, "roller")
        self._field(inner, 8, "ecc")
        self._field(inner, 9, "rim")
        self._field(inner, 10, "zout")
        self._field(inner, 11, "rd")
        self._field(inner, 12, "rpin")
        self._field(inner, 13, "tol").insert(0, "5")
        self._field(inner, 14, "nalt").insert(0, "3")
        self._field(inner, 15, "torque")
        self.torque_hint_label = tk.Label(
            inner, bg=theme.COLORS["surface"],
            fg=theme.COLORS["primary_strong"], anchor="w",
            justify="left", wraplength=220, font=theme.serif(8, "italic"))
        self.torque_hint_label.grid(row=16, column=0, columnspan=2,
                                    sticky="w", pady=(0, 4))
        self._field(inner, 17, "shaft_hole")
        self._field(inner, 18, "reserve")

        self.bearings_var = tk.BooleanVar(value=False)
        self.bearings_cb = tk.Checkbutton(
            inner, variable=self.bearings_var,
            command=self._on_bearings_toggle,
            bg=theme.COLORS["surface"], fg=theme.COLORS["text"],
            activebackground=theme.COLORS["surface"],
            selectcolor=FIELD_BG, font=theme.serif(10))
        self.bearings_cb.grid(row=19, column=0, columnspan=2, sticky="w",
                              pady=(6, 0))
        self.bearing_seat_var = tk.StringVar(value="eccentric")
        self.bearing_display_var = tk.StringVar(
            value=i18n.t("bearing_seat_eccentric", self._lang))
        bearing_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        bearing_frame.grid(row=20, column=0, columnspan=2,
                           sticky="we", pady=(0, 3))
        self.bearing_button = tk.Menubutton(
            bearing_frame, textvariable=self.bearing_display_var,
            relief="raised", bd=2, bg=theme.COLORS["primary_soft"],
            activebackground=theme.COLORS["primary"],
            fg=theme.COLORS["text"],
            activeforeground=theme.COLORS["surface"],
            font=theme.serif(10, "bold"))
        self._rebuild_bearing_menu()
        self.bearing_button.pack(fill="x")
        self._field(inner, 21, "bearing_id")
        self._field(inner, 22, "bearing_od")
        self._sync_bearing_states()

        export_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        export_frame.grid(row=23, column=0, columnspan=2,
                          sticky="we", pady=(14, 0))
        self._PART_VALUES = ("disc", "ring", "carrier", "pinplate", "shaft",
                             "all")
        self.part_var = tk.StringVar(value="disc")
        self.part_display_var = tk.StringVar(
            value=i18n.t("part_disc", self._lang))
        self.part_button = tk.Menubutton(
            export_frame, textvariable=self.part_display_var, relief="raised",
            bd=2, bg=theme.COLORS["primary_soft"],
            activebackground=theme.COLORS["primary"],
            fg=theme.COLORS["text"],
            activeforeground=theme.COLORS["surface"],
            font=theme.serif(10, "bold"))
        self._rebuild_part_menu()
        self.part_button.pack(fill="x", pady=(0, 3))
        self.btn_dxf = self._export_button(export_frame, self._ask_dxf)
        self.btn_fusion = self._export_button(export_frame, self._ask_fusion)
        self.btn_inventor = self._export_button(export_frame,
                                                self._ask_inventor)
        self.btn_refresh = self._export_button(export_frame,
                                               self.recalculate)
        for btn in (self.btn_refresh, self.btn_dxf, self.btn_fusion,
                    self.btn_inventor):
            btn.pack(fill="x", pady=3)

    def _export_button(self, parent, command):
        return tk.Button(parent, command=command, relief="raised", bd=2,
                         bg=theme.COLORS["primary_soft"],
                         activebackground=theme.COLORS["primary"],
                         fg=theme.COLORS["text"],
                         activeforeground=theme.COLORS["surface"],
                         font=theme.serif(10, "bold"))

    def _rebuild_part_menu(self):
        menu = tk.Menu(self.part_button, tearoff=0,
                       bg=theme.COLORS["surface"],
                       fg=theme.COLORS["text"],
                       activebackground=theme.COLORS["primary"],
                       activeforeground=theme.COLORS["surface"],
                       font=theme.serif(10))
        for value in self._PART_VALUES:
            menu.add_command(
                label=i18n.t("part_" + value, self._lang),
                command=lambda v=value: self._set_part(v))
        self.part_button.config(menu=menu)

    def _set_part(self, value):
        self.part_var.set(value)
        self.part_display_var.set(i18n.t("part_" + value, self._lang))

    _BEARING_SEATS = ("eccentric", "output_pins")

    def _rebuild_bearing_menu(self):
        menu = tk.Menu(self.bearing_button, tearoff=0,
                       bg=theme.COLORS["surface"],
                       fg=theme.COLORS["text"],
                       activebackground=theme.COLORS["primary"],
                       activeforeground=theme.COLORS["surface"],
                       font=theme.serif(10))
        for seat in self._BEARING_SEATS:
            menu.add_command(
                label=i18n.t("bearing_seat_" + seat, self._lang),
                command=lambda s=seat: self._set_bearing_seat(s))
        self.bearing_button.config(menu=menu)

    def _set_bearing_seat(self, seat):
        self.bearing_seat_var.set(seat)
        self.bearing_display_var.set(
            i18n.t("bearing_seat_" + seat, self._lang))
        self.recalculate()

    def _sync_bearing_states(self):
        state = "normal" if self.bearings_var.get() else "disabled"
        self.bearing_button.config(state=state)
        self.bearing_id_entry.config(state=state)
        self.bearing_od_entry.config(state=state)

    def _on_bearings_toggle(self):
        self._sync_bearing_states()
        self.recalculate()

    # the schematic card hosts the top view and the annotated part
    # diagrams; the legend belongs to the top view only
    _DIAGRAM_VALUES = ("top", "disc", "ring", "carrier", "pinplate",
                       "shaft", "assembly")

    @staticmethod
    def _diagram_key(value):
        if value == "top":
            return "diagram_view_top"
        if value == "assembly":
            return "part_assembly"
        return "part_" + value

    def _rebuild_diagram_menu(self):
        menu = tk.Menu(self.diagram_button, tearoff=0,
                       bg=theme.COLORS["surface"],
                       fg=theme.COLORS["text"],
                       activebackground=theme.COLORS["primary"],
                       activeforeground=theme.COLORS["surface"],
                       font=theme.serif(10))
        for value in self._DIAGRAM_VALUES:
            menu.add_command(
                label=i18n.t(self._diagram_key(value), self._lang),
                command=lambda v=value: self._set_diagram(v))
        self.diagram_button.config(menu=menu)

    def _set_diagram(self, value):
        self.diagram_var.set(value)
        self.diagram_display_var.set(
            i18n.t(self._diagram_key(value), self._lang))
        if getattr(self, "_design", None) is not None:
            self._draw_schematic(self._design)

    def _build_schematic(self, inner):
        self.schematic = tk.Canvas(inner, width=CANVAS, height=CANVAS,
                                   bg=theme.COLORS["surface"],
                                   highlightthickness=2,
                                   highlightbackground=theme.COLORS["border"])
        self.schematic.pack(fill="x")
        # view selector: top view or one annotated part diagram
        self.diagram_var = tk.StringVar(value="top")
        self.diagram_display_var = tk.StringVar(
            value=i18n.t("diagram_view_top", self._lang))
        self.diagram_button = tk.Menubutton(
            inner, textvariable=self.diagram_display_var, relief="raised",
            bd=2, bg=theme.COLORS["primary_soft"],
            activebackground=theme.COLORS["primary"],
            fg=theme.COLORS["text"],
            activeforeground=theme.COLORS["surface"],
            font=theme.serif(10, "bold"))
        self._rebuild_diagram_menu()
        self.diagram_button.pack(fill="x", pady=(8, 0))
        self.legend_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.legend_frame.pack(fill="x", pady=(8, 0))
        self.legend_labels = []
        self.legend_swatches = []
        for key, color_key, style in LEGEND_SWATCHES:
            color = theme.COLORS[SCHEMATIC_COLORS[color_key]]
            row = tk.Frame(self.legend_frame, bg=theme.COLORS["surface"])
            row.pack(fill="x")
            # small sample of the element, same color and style as the
            # drawing, so the legend name is identifiable at a glance
            swatch = tk.Canvas(row, width=34, height=12,
                               bg=theme.COLORS["surface"],
                               highlightthickness=0)
            swatch.pack(side="left")
            if style == "line":
                swatch.create_line(2, 6, 32, 6, fill=color, width=3,
                                   tag="sample")
            elif color_key == "envelope":
                swatch.create_oval(4, 1, 30, 11, outline=color, width=1,
                                   dash=(3, 2), tag="sample")
            else:
                swatch.create_oval(10, 1, 24, 11, outline=color, width=1,
                                   tag="sample")
            swatch._legend_key = key
            swatch._legend_color = color
            self.legend_swatches.append(swatch)
            lbl = tk.Label(row, bg=theme.COLORS["surface"],
                           fg=theme.COLORS["text"], anchor="w",
                           font=theme.serif(9))
            lbl.pack(side="left", padx=(6, 0))
            self.legend_labels.append(lbl)

    def _build_results(self, inner):
        self.kin_label = tk.Label(inner, bg=theme.COLORS["surface"],
                                  fg=theme.COLORS["text"], anchor="w",
                                  wraplength=340, justify="left",
                                  font=theme.serif(10, "bold"))
        self.kin_label.pack(fill="x")
        self._wrap_labels = [self.kin_label]
        self.checks_title = tk.Label(inner, bg=theme.COLORS["surface"],
                                     fg=theme.COLORS["primary_strong"],
                                     font=theme.serif(11, "bold"))
        self.checks_title.pack(fill="x", pady=(10, 2))
        self.checks_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.checks_frame.pack(fill="x")
        self.guidance_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.guidance_frame.pack(fill="x")
        self.alts_title = tk.Label(inner, bg=theme.COLORS["surface"],
                                   fg=theme.COLORS["primary_strong"],
                                   font=theme.serif(11, "bold"))
        self.alts_title.pack(fill="x", pady=(10, 2))
        self.alts_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.alts_frame.pack(fill="x")
        self.front_table = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.front_table.pack(fill="x")
        self.parts_title = tk.Label(inner, bg=theme.COLORS["surface"],
                                    fg=theme.COLORS["primary_strong"],
                                    font=theme.serif(11, "bold"))
        self.parts_title.pack(fill="x", pady=(10, 2))
        self.parts_frame = tk.Frame(inner, bg=theme.COLORS["surface"])
        self.parts_frame.pack(fill="x")

    def _wraplength(self):
        """Wrap bound to the results column, never below the 340 px floor."""
        return max(340, self.results_inner.winfo_width() - 24)

    def _on_results_resize(self, event):
        wrap = max(340, event.width - 24)
        for lbl in self._wrap_labels:
            lbl.config(wraplength=wrap)

    def _remeasure_window(self):
        """Re-measure the size floor; never above the physical screen.

        Mode changes add or remove the RV guide strip, so the floor moves:
        without re-measuring, RV mode clips the params column with no way
        to scroll (review finding F3).
        """
        self.update_idletasks()
        self.minsize(
            min(max(1100, self.winfo_reqwidth()), self.winfo_screenwidth()),
            min(max(720, self.winfo_reqheight()), self.winfo_screenheight()))
        if self.winfo_reqheight() > self.winfo_height():
            self.geometry("")   # let the window grow to fit the new content

    # ------------------------------------------------------------ helpers
    def set_language(self, lang):
        """Switch every sentence, keeping the typed inputs."""
        self._lang = lang if lang in i18n.available_languages() else i18n.DEFAULT
        self._relabel()
        self.recalculate()

    def _on_dual_disc_toggle(self):
        dual = self.dual_disc_var.get()
        if dual:
            self._PART_VALUES = ("disc_1", "disc_2", "ring", "carrier",
                                 "pinplate", "shaft", "all")
            if self.part_var.get() == "disc":
                self._set_part("disc_1")
        else:
            self._PART_VALUES = ("disc", "ring", "carrier", "pinplate",
                                 "shaft", "all")
            if self.part_var.get() in ("disc_1", "disc_2"):
                self._set_part("disc")
        self._rebuild_part_menu()
        self.recalculate()

    def set_advanced_roller(self, text):
        self.roller_var.set(text)

    def current_design(self):
        return self._design

    def _relabel(self):
        self.title(i18n.t("app_title", self._lang))
        self.title_label.config(text=i18n.t("app_title", self._lang))
        active = (theme.COLORS["surface"], theme.COLORS["text"])
        idle = (theme.COLORS["primary"], theme.COLORS["surface"])
        for btn, is_active in ((self.lang_en, self._lang == "en"),
                               (self.lang_es, self._lang == "es")):
            btn.config(bg=(active if is_active else idle)[0],
                       fg=(active if is_active else idle)[1],
                       activebackground=(active if is_active else idle)[0])
        self.dual_disc_cb.config(text=i18n.t("field_dual_disc", self._lang))
        self.bearings_cb.config(text=i18n.t("field_bearings", self._lang))
        for key, i18n_key in (
                ("ratio", "field_ratio"), ("dmax", "field_d_max"),
                ("scale", "field_scale"),
                ("roller", "field_roller_r"), ("ecc", "field_ecc"),
                ("rim", "field_rim"), ("zout", "field_z_out"),
                ("rd", "field_rd"), ("rpin", "field_r_pin"),
                ("tol", "field_tolerance"), ("nalt", "field_n_alt"),
                ("torque", "field_torque"), ("shaft_hole", "field_shaft_hole"),
                ("reserve", "field_reserve"),
                ("bearing_id", "field_bearing_id"),
                ("bearing_od", "field_bearing_od")):
            getattr(self, key + "_label").config(
                text=i18n.t(i18n_key, self._lang))
        self.torque_hint_label.config(text=i18n.t("torque_hint", self._lang))
        self.adv_title.config(text=i18n.t("section_advanced", self._lang))
        self.checks_title.config(text=i18n.t("section_checks", self._lang))
        self.alts_title.config(text=i18n.t("section_alternatives", self._lang))
        self.parts_title.config(text=i18n.t("section_parts", self._lang))
        self.part_display_var.set(
            i18n.t("part_" + self.part_var.get(), self._lang))
        self._rebuild_part_menu()
        self.bearing_display_var.set(
            i18n.t("bearing_seat_" + self.bearing_seat_var.get(),
                   self._lang))
        self._rebuild_bearing_menu()
        self._sync_bearing_states()
        self.diagram_display_var.set(
            i18n.t(self._diagram_key(self.diagram_var.get()), self._lang))
        self._rebuild_diagram_menu()
        self.btn_refresh.config(text=i18n.t("btn_refresh", self._lang))
        self.btn_dxf.config(text=i18n.t("export_dxf", self._lang))
        self.btn_fusion.config(text=i18n.t("export_fusion", self._lang))
        self.btn_inventor.config(text=i18n.t("export_inventor", self._lang))
        for lbl, key in zip(self.legend_labels,
                            ("legend_profile", "legend_rollers",
                             "legend_envelope", "legend_output")):
            lbl.config(text=i18n.t(key, self._lang))
        for name, key in CARD_TITLE_KEYS.items():
            self.card_titles[name].config(text=i18n.t(key, self._lang))

    @staticmethod
    def _opt(var):
        text = var.get().strip()
        return cycloid.parse_number(text) if text else None

    def _show_param_info(self):
        """Window explaining what each left-column parameter does."""
        if getattr(self, "_param_info_win", None) is not None:
            self._param_info_win.destroy()
        win = tk.Toplevel(self)
        self._param_info_win = win
        win.title(i18n.t("param_info_title", self._lang))
        win.config(bg=theme.COLORS["surface"])
        text = tk.Text(win, wrap="word", width=74, height=32,
                       bg=theme.COLORS["surface"], fg=theme.COLORS["text"],
                       relief="flat", font=theme.serif(10),
                       insertbackground=theme.COLORS["text"])
        text.insert("1.0", i18n.t("param_info_body", self._lang))
        text.config(state="disabled")
        text.pack(fill="both", expand=True, padx=10, pady=10)
        win.transient(self)
        win.focus_set()

    # ------------------------------------------------------------ solve + render
    def recalculate(self):
        """Re-solve from the current inputs; errors land in the status bar."""
        try:
            i = cycloid.parse_number(self.ratio_var.get())
            d_max = cycloid.parse_number(self.dmax_var.get())
            scale_text = self.scale_var.get().strip()
            scale = cycloid.parse_number(scale_text) if scale_text else 1.0
            tol_text = self.tol_var.get().strip()
            tol = cycloid.parse_number(tol_text) if tol_text else 5.0
            nalt_text = self.nalt_var.get().strip()
            n_alt = int(cycloid.parse_number(nalt_text)) if nalt_text else 3
            torque_text = self.torque_var.get().strip()
            torque = cycloid.parse_number(torque_text) if torque_text else None
            reserve_text = self.reserve_var.get().strip()
            reserve = cycloid.parse_number(reserve_text) if reserve_text \
                else None
            d_shaft_hole = self._opt(self.shaft_hole_var)
            n_discs = 2 if self.dual_disc_var.get() else 1
            if self.bearings_var.get():
                bearing_seat = self.bearing_seat_var.get()
                bearing_id = self._opt(self.bearing_id_var)
                bearing_od = self._opt(self.bearing_od_var)
            else:
                bearing_seat = bearing_id = bearing_od = None
            design = cycloid.solve_single(
                i, d_max, scale=scale, Rr=self._opt(self.roller_var),
                e=self._opt(self.ecc_var), t_rim=self._opt(self.rim_var),
                Z_out=self._opt(self.zout_var), Rd=self._opt(self.rd_var),
                r_pin=self._opt(self.rpin_var), tolerance_pct=tol,
                bearing_seat=bearing_seat, bearing_id=bearing_id,
                bearing_od=bearing_od,
                n_alt=n_alt, language=self._lang)
            part_parts = parts.build_parts(
                design, torque, coupling_reserve=reserve,
                n_discs=n_discs, d_shaft_hole=d_shaft_hole)
        except ValueError as exc:
            self.status_label.config(
                text=i18n.t("error_input", self._lang, detail=str(exc)),
                fg=theme.COLORS["text"])
            self.status_chip.config(bg=theme.COLORS["danger"])
            return
        self._design = design
        self._parts = part_parts
        self._render(design)

    def _render(self, design):
        self.kin_label.config(text=cycloid.kinematics_line(design, self._lang))
        ring = self._parts["ring"]
        self.ring_label.config(text=i18n.t(
            "ring_diameter_line", self._lang,
            env_d=2.0 * ring["outer_r"], bore_d=2.0 * ring["inner_r"]))
        self._render_checks(design)
        self._render_alternatives(design)
        self._render_parts(design)
        self._draw_schematic(design)
        if design.feasible:
            self.status_label.config(
                text=i18n.t("status_ok", self._lang, dev=design.dev_pct),
                fg=theme.COLORS["text"])
            self.status_chip.config(bg=theme.COLORS["success"])
        else:
            self.status_label.config(
                text=i18n.t("status_infeasible", self._lang),
                fg=theme.COLORS["text"])
            self.status_chip.config(bg=theme.COLORS["danger"])

    def _render_checks(self, design):
        for child in self.checks_frame.winfo_children():
            child.destroy()
        for child in self.guidance_frame.winfo_children():
            child.destroy()
        self._wrap_labels = [self.kin_label]
        for check in design.checks:
            row = tk.Frame(self.checks_frame, bg=theme.COLORS["surface"])
            row.pack(fill="x")
            chip = tk.Label(row, width=7, font=theme.serif(9, "bold"),
                            fg=theme.COLORS["surface"],
                            bg=theme.COLORS["success"] if check.passed
                            else theme.COLORS["danger"])
            chip.config(text=i18n.t("check_pass" if check.passed
                                    else "check_fail", self._lang))
            chip.pack(side="left")
            name = tk.Label(row, bg=theme.COLORS["surface"],
                            fg=theme.COLORS["text"], anchor="w",
                            font=theme.serif(10))
            name.config(text=i18n.t("check_" + check.key, self._lang))
            name.pack(side="left", padx=(8, 4))
            numbers = "  ".join(
                "{} = {:.2f}".format(k, v) if isinstance(v, (int, float))
                else "{} = {}".format(k, v)
                for k, v in check.values.items())
            # own wrapped line: an unwrapped numbers string inflates the
            # card's requested width past the screen (review finding F1)
            numbers_lbl = tk.Label(row, bg=theme.COLORS["surface"],
                                   fg=theme.COLORS["border"], anchor="w",
                                   wraplength=self._wraplength(),
                                   justify="left", font=theme.mono(9))
            numbers_lbl.config(text=numbers)
            numbers_lbl.pack(fill="x", padx=(60, 0))
            self._wrap_labels.append(numbers_lbl)
        for entry in design.guidance:
            sentence = tk.Label(self.guidance_frame,
                                bg=theme.COLORS["surface"],
                                fg=theme.COLORS["danger"], anchor="w",
                                wraplength=self._wraplength(), justify="left",
                                font=theme.serif(9))
            sentence.config(text="→ " + i18n.t(entry["key"], self._lang,
                                               **entry["values"]))
            sentence.pack(fill="x")
            self._wrap_labels.append(sentence)

    def _render_alternatives(self, design):
        for child in self.alts_frame.winfo_children():
            child.destroy()
        if not design.alternatives:
            none_lbl = tk.Label(self.alts_frame,
                                bg=theme.COLORS["surface"],
                                fg=theme.COLORS["canvas_ink"],
                                anchor="w", font=theme.serif(9))
            none_lbl.config(text=i18n.t("alt_none", self._lang))
            none_lbl.pack(fill="x")
            return
        for alt in design.alternatives:
            state = i18n.t("check_pass" if alt["failed"] is None
                           else "check_fail", self._lang)
            row_lbl = tk.Label(self.alts_frame,
                               bg=theme.COLORS["surface"],
                               fg=theme.COLORS["text"], anchor="w",
                               font=theme.serif(9))
            row_lbl.config(text=i18n.t("alt_row", self._lang, zc=alt["Zc"],
                                       dev="{:.2f}".format(alt["dev_pct"]),
                                       state=state))
            row_lbl.pack(fill="x")

    def _render_parts(self, design):
        """Transmission parts section: one line per part plus the coupling
        table; the parts guidance lands at the end of the guidance frame."""
        for child in self.parts_frame.winfo_children():
            child.destroy()
        p = self._parts
        rows = []
        rows.append(i18n.t("parts_carrier_line", self._lang,
                           plate_r=p["carrier"]["plate_r"], z=design.Z_out,
                           pin_r=design.r_pin, pcd=design.Rd))
        rows.append(i18n.t("parts_ring_line", self._lang,
                           inner_r=p["ring"]["inner_r"],
                           outer_r=p["ring"]["outer_r"], z=design.Zp,
                           pin_r=p["ring"]["pin_r"]))
        rows.append(i18n.t("parts_pinplate_line", self._lang,
                           plate_r=p["pin_plate"]["plate_r"],
                           bore_r=p["pin_plate"]["bore_r"],
                           z=design.Zp, pin_r=p["pin_plate"]["pin_r"],
                           pcd=design.R))
        if p["shaft"] is not None:
            s = p["shaft"]
            key = ("parts_shaft_dual_line" if s.get("n_discs", 1) == 2
                   else "parts_shaft_line")
            rows.append(i18n.t(key, self._lang,
                               d_in=s["d_in"], d_ecc=s["d_ecc"], e=s["offset"],
                               t=s["l_ecc"]))
        else:
            rows.append(i18n.t("parts_no_torque", self._lang))
        rows.append(i18n.t("parts_coupling_title", self._lang))
        for key, values in p["coupling"]:
            rows.append(i18n.t(key, self._lang, **values))
        for text in rows:
            lbl = tk.Label(self.parts_frame, bg=theme.COLORS["surface"],
                           fg=theme.COLORS["text"], anchor="w",
                           wraplength=self._wraplength(), justify="left",
                           font=theme.serif(9))
            lbl.config(text=text)
            lbl.pack(fill="x")
            self._wrap_labels.append(lbl)
        for key, values in p["guidance"]:
            sentence = tk.Label(self.guidance_frame,
                                bg=theme.COLORS["surface"],
                                fg=theme.COLORS["danger"], anchor="w",
                                wraplength=self._wraplength(), justify="left",
                                font=theme.serif(9))
            sentence.config(text="→ " + i18n.t(key, self._lang, **values))
            sentence.pack(fill="x")
            self._wrap_labels.append(sentence)

    def _draw_schematic(self, design):
        if self.diagram_var.get() != "top":
            self.legend_frame.pack_forget()
            diagrams.draw_part(self.schematic, design, self._parts,
                               self.diagram_var.get(), self._lang)
            return
        self.legend_frame.pack(fill="x", pady=(8, 0))
        self._draw_top_view(design)

    def _draw_top_view(self, design):
        c = self.schematic
        c.delete("all")
        # millimeter grid paper under the drawing
        for gx in range(0, CANVAS + 1, GRID_STEP):
            c.create_line(gx, 0, gx, CANVAS,
                          fill=theme.COLORS["primary_soft"], tag="gridpaper")
        for gy in range(0, CANVAS + 1, GRID_STEP):
            c.create_line(0, gy, CANVAS, gy,
                          fill=theme.COLORS["primary_soft"], tag="gridpaper")
        cx = cy = CANVAS / 2.0
        scale = (CANVAS / 2.0 - 14) / (design.D_max / 2.0)

        def xy(x, y):
            return (cx + x * scale, cy - y * scale)

        def circle(x, y, r, **kw):
            px, py = xy(x, y)
            pr = r * scale
            return c.create_oval(px - pr, py - pr, px + pr, py + pr, **kw)

        circle(0, 0, design.D_max / 2.0,
               outline=theme.COLORS[SCHEMATIC_COLORS["envelope"]],
               width=1, tag="envelope")
        for k in range(72):                      # ground hatch: fixed ring
            a = 2.0 * math.pi * k / 72.0
            x1, y1 = xy((design.D_max / 2.0) * math.cos(a),
                        (design.D_max / 2.0) * math.sin(a))
            x2, y2 = xy((design.D_max / 2.0 + 4.0 / scale) * math.cos(a + 0.05),
                        (design.D_max / 2.0 + 4.0 / scale) * math.sin(a + 0.05))
            c.create_line(x1, y1, x2, y2,
                          fill=theme.COLORS[SCHEMATIC_COLORS["hatch"]], tag="hatch")
        circle(0, 0, design.R,
               outline=theme.COLORS[SCHEMATIC_COLORS["pitch"]],
               dash=(4, 3), tag="pitch")
        for j in range(design.Zp):
            a = 2.0 * math.pi * j / design.Zp
            circle(design.R * math.cos(a), design.R * math.sin(a),
                   design.Rr, outline=theme.COLORS[SCHEMATIC_COLORS["rollers"]],
                   width=1,
                   tag="rollers")
        profile = design.profile
        for k in range(len(profile)):
            x1, y1 = xy(*profile[k])
            x2, y2 = xy(*profile[(k + 1) % len(profile)])
            c.create_line(x1, y1, x2, y2,
                          fill=theme.COLORS[SCHEMATIC_COLORS["profile"]], width=2,
                          tag="profile")
        for j in range(design.Z_out):
            a = 2.0 * math.pi * j / design.Z_out
            circle(design.Rd * math.cos(a), design.Rd * math.sin(a),
                   design.hole_r, outline=theme.COLORS[SCHEMATIC_COLORS["output"]],
                   width=1,
                   tag="output")
        circle(0, 0, design.bore_r,
               outline=theme.COLORS[SCHEMATIC_COLORS["output"]],
               width=1, tag="output")

    # ------------------------------------------------------------ exports
    def _part_export_opts(self):
        torque_text = self.torque_var.get().strip()
        torque = cycloid.parse_number(torque_text) if torque_text else None
        reserve_text = self.reserve_var.get().strip()
        reserve = cycloid.parse_number(reserve_text) if reserve_text else None
        d_shaft_hole = self._opt(self.shaft_hole_var)
        n_discs = 2 if self.dual_disc_var.get() else 1
        return torque, reserve, n_discs, d_shaft_hole

    def _all_parts_list(self, n_discs):
        if n_discs == 2:
            return (("disco_1", "disc_1"), ("disco_2", "disc_2"),
                    ("ring", "ring"), ("carrier", "carrier"),
                    ("pinplate", "pinplate"), ("shaft", "shaft"))
        return (("disc", "disc"), ("ring", "ring"), ("carrier", "carrier"),
                ("pinplate", "pinplate"), ("shaft", "shaft"))

    def export_dxf(self, path):
        part = self.part_var.get()
        torque, reserve, n_discs, d_shaft_hole = self._part_export_opts()
        if part == "all":
            base, ext = os.path.splitext(path)
            for suffix, value in self._all_parts_list(n_discs):
                dxf.write_dxf(base + "_" + suffix + ext, self._design,
                              part=value, T_in=torque,
                              coupling_reserve=reserve, n_discs=n_discs,
                              d_shaft_hole=d_shaft_hole)
            return
        dxf.write_dxf(path, self._design, part=part, T_in=torque,
                      coupling_reserve=reserve, n_discs=n_discs,
                      d_shaft_hole=d_shaft_hole)

    def export_fusion(self, path):
        part = self.part_var.get()
        torque, reserve, n_discs, d_shaft_hole = self._part_export_opts()
        if part == "all":
            base, ext = os.path.splitext(path)
            for suffix, value in self._all_parts_list(n_discs):
                text = fusion_export.generate_fusion_script(
                    self._design, part=value, T_in=torque,
                    coupling_reserve=reserve, n_discs=n_discs,
                    d_shaft_hole=d_shaft_hole)
                with open(base + "_" + suffix + ext, "w",
                          encoding="ascii") as fh:
                    fh.write(text)
            return
        with open(path, "w", encoding="ascii") as fh:
            fh.write(fusion_export.generate_fusion_script(
                self._design, part=part, T_in=torque,
                coupling_reserve=reserve, n_discs=n_discs,
                d_shaft_hole=d_shaft_hole))

    def export_inventor(self, path):
        part = self.part_var.get()
        torque, reserve, n_discs, d_shaft_hole = self._part_export_opts()
        if part == "all":
            base, ext = os.path.splitext(path)
            for suffix, value in self._all_parts_list(n_discs):
                text = inventor_export.generate_inventor_snippet(
                    self._design, part=value, T_in=torque,
                    coupling_reserve=reserve, n_discs=n_discs,
                    d_shaft_hole=d_shaft_hole)
                with open(base + "_" + suffix + ext, "w",
                          encoding="ascii") as fh:
                    fh.write(text)
            return
        with open(path, "w", encoding="ascii") as fh:
            fh.write(inventor_export.generate_inventor_snippet(
                self._design, part=part, T_in=torque,
                coupling_reserve=reserve, n_discs=n_discs,
                d_shaft_hole=d_shaft_hole))

    def _ask_dxf(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".dxf", filetypes=[("DXF", "*.dxf")])
        if path:
            try:
                self.export_dxf(path)
            except (ValueError, OSError) as exc:
                self._export_error(exc)

    def _ask_fusion(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".py", filetypes=[("Python", "*.py")])
        if path:
            try:
                self.export_fusion(path)
            except (ValueError, OSError) as exc:
                self._export_error(exc)

    def _ask_inventor(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Text", "*.txt")])
        if path:
            try:
                self.export_inventor(path)
            except (ValueError, OSError) as exc:
                self._export_error(exc)

    def _export_error(self, exc):
        self.status_label.config(
            text=i18n.t("error_input", self._lang, detail=str(exc)),
            fg=theme.COLORS["text"])
        self.status_chip.config(bg=theme.COLORS["danger"])


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
