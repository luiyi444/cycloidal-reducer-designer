"""Annotated per-part diagrams on the schematic canvas.

Every view draws the part exactly as its CAD export does - same layer
meaning as the DXF - and names each element with a leader-line callout
carrying the live values of the design on screen, so every number in
the parts panel can be located on the shape. The assembly view is a
side section of the whole transmission: the input stub crossing the
roller-pin plate bore, the eccentric journal and bearing inside the
disc, the rollers nesting between disc lobes and ring bore, and the
output carrier pins crossing the disc from the far face.
"""
from __future__ import annotations

import math

import cycloid
import i18n
import theme

# diagram element -> theme color key; the leader lines reuse the color
# of the element they name, like the README figures
COLORS = {
    "profile": "primary_strong",
    "profile_fill": "primary_soft",
    "rollers": "border",
    "envelope": "canvas_ink",
    "output": "primary",
    "pitch": "border",
    "journal": "warning",
    "stub": "shadow",
    "bearing": "border",
    "plate_fill": "primary_soft",
    "plate_edge": "shadow",
    "ring_fill": "surface_muted",
    "disc_fill": "primary_soft",
    "callout": "text",
    "note": "canvas_ink",
}

LEFT_BAND = 118      # px reserved for left-hand callout labels
RIGHT_BAND = 118     # px reserved for right-hand callout labels
TOP_BAND = 26        # px kept clear above the geometry
NOTE_BAND = 26       # px for the footnote line under the geometry


class _View:
    """Millimeter-to-pixel mapping plus the drawing primitives shared by
    every diagram view."""

    def __init__(self, canvas, design, lang):
        self.c = canvas
        self.d = design
        self.lang = lang
        self.w = int(float(canvas["width"]))
        self.h = int(float(canvas["height"]))
        self.scale = 1.0
        self.cx = self.w / 2.0
        self.cy = self.h / 2.0

    def fit(self, half_w_mm, half_h_mm, left=LEFT_BAND, right=RIGHT_BAND,
            top=TOP_BAND, bottom=NOTE_BAND):
        """Center a millimeter span in the drawing area and set scale."""
        avail_w = self.w - left - right
        avail_h = self.h - top - bottom
        self.scale = min(avail_w / (2.0 * half_w_mm),
                         avail_h / (2.0 * half_h_mm))
        self.cx = left + avail_w / 2.0
        self.cy = top + avail_h / 2.0

    def xy(self, x, y):
        return (self.cx + x * self.scale, self.cy - y * self.scale)

    def color(self, key):
        """Resolve a diagram key, a theme key or a literal hex color.
        Idempotent: a resolved color passes through unchanged."""
        if key.startswith("#"):
            return key
        if key in theme.COLORS:
            return theme.COLORS[key]
        return theme.COLORS[COLORS[key]]

    def circle(self, x, y, r, fill=None, outline="callout", width=1,
               dash=None):
        px, py = self.xy(x, y)
        pr = r * self.scale
        return self.c.create_oval(
            px - pr, py - pr, px + pr, py + pr,
            fill=(theme.COLORS["surface"] if fill is None
                  else (fill if fill.startswith("#") else self.color(fill))),
            outline=self.color(outline), width=width, dash=dash)

    def rect(self, x1, y1, x2, y2, fill, outline, width=1):
        a = self.xy(x1, y1)
        b = self.xy(x2, y2)
        return self.c.create_rectangle(
            min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]),
            max(a[1], b[1]), fill=self.color(fill),
            outline=self.color(outline), width=width)

    def line(self, x1, y1, x2, y2, color="callout", width=1, dash=None):
        a = self.xy(x1, y1)
        b = self.xy(x2, y2)
        return self.c.create_line(a[0], a[1], b[0], b[1],
                                  fill=self.color(color), width=width,
                                  dash=dash)

    def text(self, x_px, y_px, s, color="callout", anchor="center",
             size=9, bold=False, wrap=None):
        item = self.c.create_text(
            x_px, y_px, text=s, fill=self.color(color), anchor=anchor,
            font=theme.serif(size, "bold" if bold else "normal"))
        if wrap:
            self.c.itemconfig(item, width=wrap)
        return item

    def callout(self, gx, gy, side, y_px, key, color_key="callout", **values):
        """Leader line from a geometry point to a label in the side band.

        side="left" right-aligns the label in the left band; side="right"
        left-aligns it in the right band. Long labels wrap inside the
        band. The leader carries the color of the element it names."""
        color = self.color(color_key)
        text = i18n.t(key, self.lang, **values)
        wrap = LEFT_BAND - 24
        if side == "left":
            lx = LEFT_BAND - 8
            sx = lx + 4
            self.text(lx, y_px, text, color, anchor="e", wrap=wrap)
        else:
            lx = self.w - RIGHT_BAND + 8
            sx = lx - 4
            self.text(lx, y_px, text, color, anchor="w", wrap=wrap)
        px, py = self.xy(gx, gy)
        self.c.create_line(sx, y_px, px, py, fill=color, arrow="last")

    def note(self, key, **values):
        self.text(self.w / 2.0, self.h - 12,
                  i18n.t(key, self.lang, **values), "note", size=8)

    def message(self, key, **values):
        self.text(self.w / 2.0, self.h / 2.0,
                  i18n.t(key, self.lang, **values), "callout", size=10,
                  wrap=self.w - 80)

    def hatch_ring(self, r, n=48, tick=4.0):
        """Ground hatch around a circle: the fixed part."""
        for k in range(n):
            a = 2.0 * math.pi * k / n
            x1, y1 = self.xy(r * math.cos(a), r * math.sin(a))
            x2, y2 = self.xy(
                (r + tick / self.scale) * math.cos(a + 0.05),
                (r + tick / self.scale) * math.sin(a + 0.05))
            self.c.create_line(x1, y1, x2, y2, fill=self.color("envelope"))

    def hatch_band(self, x1, y1, x2, y2, color_key="bearing", step=3.0):
        """Diagonal hatch inside a rectangular band (the bearing rings)."""
        color = self.color(color_key)
        x = x1
        while x < x2:
            a = self.xy(x, y1)
            b = self.xy(min(x + (y2 - y1), x2), y2)
            self.c.create_line(a[0], a[1], b[0], b[1], fill=color)
            x += step


def _front_view(view, r_max, painter, callouts, note_key=None,
                note_vals=None):
    """Shared scaffold for the circular front views: fit, paint, annotate."""
    view.fit(r_max + 3.0, r_max + 3.0)
    painter()
    callouts(view.h / 2.0)
    if note_key:
        view.note(note_key, **(note_vals or {}))


def _draw_disc(v, disc=1):
    d = v.d

    def painter():
        v.circle(0, 0, d.D_max * d.scale / 2.0, outline="envelope", dash=(4, 3))
        v.circle(0, 0, d.R, outline="pitch", dash=(4, 3))
        for j in range(d.Zp):
            a = 2.0 * math.pi * j / d.Zp
            v.circle(d.R * math.cos(a), d.R * math.sin(a), d.Rr,
                     outline="rollers")
        pts = d.profile
        poly = []
        for x, y in pts:
            poly.extend(v.xy(x, y))
        v.c.create_polygon(poly, fill=v.color("profile_fill"), outline="")
        for k in range(len(pts)):
            x1, y1 = v.xy(*pts[k])
            x2, y2 = v.xy(*pts[(k + 1) % len(pts)])
            v.c.create_line(x1, y1, x2, y2, fill=v.color("profile"),
                            width=2)
        for a in cycloid.output_hole_angles(d, disc=disc):
            v.circle(d.Rd * math.cos(a), d.Rd * math.sin(a), d.hole_r,
                     outline="output", width=2)
        v.circle(0, 0, d.bore_r, outline="stub", width=2)

    max_r = max(math.hypot(x, y) for x, y in d.profile)

    def callouts(mid):
        v.callout(max_r * 0.5, max_r * 0.5, "right", mid - 70,
                  "diagram_disc_profile", "profile")
        v.callout(d.Rd, d.hole_r, "right", mid + 10, "diagram_disc_output",
                  "output")
        v.callout(0, -d.bore_r, "left", mid + 60, "diagram_disc_bore",
                  "stub")
        v.callout(0, d.R, "left", mid - 70, "diagram_disc_refs", "pitch")

    _front_view(v, d.D_max * d.scale / 2.0, painter, callouts)


def _draw_ring(v):
    d = v.d

    def painter():
        v.circle(0, 0, d.D_max * d.scale / 2.0, fill="ring_fill", outline="stub",
                 width=2)
        v.hatch_ring(d.D_max * d.scale / 2.0)
        v.circle(0, 0, d.R + d.Rr, fill="surface")
        for j in range(d.Zp):
            a = 2.0 * math.pi * j / d.Zp
            v.circle(d.R * math.cos(a), d.R * math.sin(a), 0.6 * d.Rr,
                     fill="stub")

    def callouts(mid):
        v.callout(d.D_max * d.scale / 2.0 * 0.72, d.D_max * d.scale / 2.0 * 0.72, "right",
                  mid - 60, "diagram_ring_annulus", "stub")
        v.callout(d.R, -0.6 * d.Rr, "left", mid + 40, "diagram_ring_pins",
                  "rollers")

    _front_view(v, d.D_max * d.scale / 2.0, painter, callouts, "diagram_ring_note")


def _draw_carrier(v):
    d = v.d
    plate_r = d.Rd + d.r_pin + d.t_rim

    def painter():
        v.circle(0, 0, plate_r, fill="plate_fill", outline="plate_edge",
                 width=2)
        for j in range(d.Z_out):
            a = 2.0 * math.pi * j / d.Z_out
            v.circle(d.Rd * math.cos(a), d.Rd * math.sin(a), d.r_pin,
                     fill="stub", outline="stub")
        v.circle(0, 0, d.Rd / 3.0)

    def callouts(mid):
        v.callout(plate_r * 0.72, plate_r * 0.72, "right", mid - 70,
                  "diagram_carrier_plate", "plate_edge")
        v.callout(d.Rd, d.r_pin, "right", mid + 30, "diagram_carrier_pins",
                  "stub")
        v.callout(0, -d.Rd / 3.0, "left", mid + 50, "diagram_carrier_hub",
                  "output")

    _front_view(v, plate_r, painter, callouts)


def _draw_pinplate(v):
    d = v.d
    plate_r = v.plate_r

    def painter():
        v.circle(0, 0, plate_r, fill="plate_fill", outline="plate_edge",
                 width=2)
        for j in range(d.Zp):
            a = 2.0 * math.pi * j / d.Zp
            v.circle(d.R * math.cos(a), d.R * math.sin(a), v.pin_r,
                     fill="stub", outline="stub")
        v.circle(0, 0, v.bore_r)

    def callouts(mid):
        v.callout(plate_r * 0.72, plate_r * 0.72, "right", mid - 70,
                  "diagram_pinplate_plate", "plate_edge")
        v.callout(d.R, v.pin_r, "right", mid + 30, "diagram_pinplate_pins",
                  "stub")
        v.callout(0, -v.bore_r, "left", mid + 50, "diagram_pinplate_bore",
                  "output")

    _front_view(v, plate_r, painter, callouts)


def _draw_shaft(v, p):
    s = p["shaft"]
    if s is None:
        v.message("parts_no_torque")
        return
    d = v.d
    dual = s.get("n_discs", 1) == 2
    r_max = max(d.bore_r, s["d_ecc"] / 2.0 + (s["offset"] if dual else 0.0))

    def painter():
        # front view in the upper half
        v.cy = v.h * 0.34
        v.scale = min((v.w - LEFT_BAND - RIGHT_BAND) / (2.0 * (r_max + 2.0)),
                      (v.h * 0.42) / (r_max + 2.0))
        v.circle(0, 0, d.bore_r, outline="bearing", dash=(4, 3))
        for jx, jy, jr in s["journals"]:
            v.circle(jx, jy, jr, fill="journal", outline="journal")
        v.circle(0.0, 0.0, s["d_in"] / 2.0, fill="plate_fill",
                 outline="stub", width=2)
        if s.get("d_hole") is not None:
            v.circle(0.0, 0.0, s["d_hole"] / 2.0, fill="surface",
                     outline="stub", width=2)
        centers = [0.0] + [jx for jx, _jy, _jr in s["journals"]]
        for cx in centers:
            x1, y1 = v.xy(cx - 0.9, 0.0)
            x2, y2 = v.xy(cx + 0.9, 0.0)
            v.c.create_line(x1, y1, x2, y2, fill=v.color("stub"))
            x1, y1 = v.xy(cx, -0.9)
            x2, y2 = v.xy(cx, 0.9)
            v.c.create_line(x1, y1, x2, y2, fill=v.color("stub"))
        # eccentricity dimension under the front view
        dim_y = v.cy + (r_max + 1.2) * v.scale
        a = v.xy(-s["offset"] if dual else 0.0, 0.0)
        b = v.xy(s["offset"], 0.0)
        v.c.create_line(a[0], v.cy, a[0], dim_y,
                        fill=v.color("envelope"))
        v.c.create_line(b[0], v.cy, b[0], dim_y,
                        fill=v.color("envelope"))
        v.c.create_line(a[0], dim_y, b[0], dim_y, fill=v.color("envelope"),
                        arrow="both")
        dim_lbl = ("2e = {:.2f} mm (180 deg)".format(2.0 * s["offset"])
                   if dual else "e = {:.2f} mm".format(s["offset"]))
        v.text((a[0] + b[0]) / 2.0, dim_y + 11, dim_lbl, "callout", size=8)
        # side view strip in the lower half, DXF style: rectangles
        # on one baseline, lengths from the coupling table
        n_j = 2 if dual else 1
        total = n_j * s["l_ecc"] + s["l_couple"]
        sx = (v.w - LEFT_BAND - RIGHT_BAND - 20.0) / total
        sy = min(3.0 * sx, (v.h * 0.14) / (s["d_ecc"] / 2.0 + s["offset"]))
        base = v.h * 0.80
        x0 = (v.w - total * sx) / 2.0
        jw = s["l_ecc"] * sx
        sw = s["l_couple"] * sx
        jh = s["d_ecc"] / 2.0 * sy
        sh = s["d_in"] / 2.0 * sy
        if dual:
            ey = s["offset"] * sy
            v.c.create_rectangle(x0, base - ey - jh, x0 + jw, base - ey + jh,
                                 fill=v.color("journal"),
                                 outline=v.color("journal"))
            v.c.create_rectangle(x0 + jw, base + ey - jh,
                                 x0 + 2 * jw, base + ey + jh,
                                 fill=v.color("journal"),
                                 outline=v.color("journal"))
            stub_x = x0 + 2 * jw
            v.text(x0 + jw, base + ey + jh + 12,
                   "2x {:.2f}".format(s["l_ecc"]), "journal", size=8)
        else:
            v.c.create_rectangle(x0, base - jh, x0 + jw, base + jh,
                                 fill=v.color("journal"),
                                 outline=v.color("journal"))
            stub_x = x0 + jw
            v.text(x0 + jw / 2.0, base + jh + 12,
                   "{:.2f}".format(s["l_ecc"]), "journal", size=8)
        v.c.create_rectangle(stub_x, base - sh, stub_x + sw, base + sh,
                             fill=v.color("plate_fill"),
                             outline=v.color("stub"), width=2)
        v.c.create_line(x0 - 8, base, x0 + total * sx + 8, base,
                        fill=v.color("envelope"), dash=(6, 3))
        v.text(stub_x + sw / 2.0, base + sh + 12,
               "{:.2f}".format(s["l_couple"]), "stub", size=8)

    def callouts(mid):
        v.cy = v.h * 0.34
        v.callout(s["offset"] + s["d_ecc"] / 4.0, s["d_ecc"] / 4.0,
                  "right", mid - 60, "diagram_journal", "journal")
        v.callout(0.0, -s["d_in"] / 4.0, "right", mid + 40,
                  "diagram_stub", "stub")
        v.callout(-d.bore_r * 0.7, d.bore_r * 0.7, "left", mid - 60,
                  "diagram_bearing_ref", "bearing")

    _front_view(v, r_max, painter, callouts, "diagram_shaft_side")


def _draw_assembly(v, p):
    s = p["shaft"]
    if s is None:
        v.message("parts_no_torque")
        return
    d = v.d
    e = s["offset"]
    s_span = d.R + d.Rr
    disc_t = 0.30 * s_span                 # schematic widths: your call
    ring_ext = 0.05 * s_span
    plate_w = 0.10 * s_span
    pin_gap = 0.06 * s_span                # carrier face to disc face
    prof_r = max(math.hypot(x, y) for x, y in d.profile)
    r_out = d.D_max * d.scale / 2.0
    pp = p["pin_plate"]
    car = p["carrier"]
    ring_x0 = -ring_ext
    plate_x1 = ring_x0                     # pin plate meets the ring face

    def painter():
        # cycloid disc, sectioned on its own center (e above the input axis)
        v.rect(0.0, e + d.bore_r, disc_t, e + prof_r, "disc_fill", "profile")
        v.rect(0.0, -e - prof_r, disc_t, -e - d.bore_r,
               "disc_fill", "profile")
        # fixed ring, sectioned: two slabs, ground-hatched outside
        v.rect(ring_x0, s_span, disc_t + ring_ext, r_out,
               "ring_fill", "stub", width=2)
        v.rect(ring_x0, -r_out, disc_t + ring_ext, -s_span,
               "ring_fill", "stub", width=2)
        v.hatch_ring(r_out, n=48)
        # roller pin plate on the input face: its central bore clears the
        # stub sweep (that is why it is the disc bore plus e)
        v.rect(plate_x1 - plate_w, pp["bore_r"], plate_x1, pp["plate_r"],
               "plate_fill", "plate_edge", width=2)
        v.rect(plate_x1 - plate_w, -pp["plate_r"], plate_x1, -pp["bore_r"],
               "plate_fill", "plate_edge", width=2)
        # roller pins from the plate to the roller plane; rollers nest
        # between ring bore and disc lobes, sleeves over the pins
        for sign in (1.0, -1.0):
            v.rect(disc_t / 2.0, sign * d.R - pp["pin_r"],
                   plate_x1, sign * d.R + pp["pin_r"], "stub", "stub")
            v.circle(disc_t / 2.0, sign * d.R, d.Rr, fill="surface",
                     outline="rollers", width=2)
        # eccentric bearing: hatched wall between journal and bore
        v.hatch_band(0.0, e + s["d_ecc"] / 2.0, disc_t, e + d.bore_r)
        v.hatch_band(0.0, -e - d.bore_r, disc_t, -e - s["d_ecc"] / 2.0)
        # journal inside the bearing, stub back through the plate bore
        v.rect(0.0, e - s["d_ecc"] / 2.0, disc_t, e + s["d_ecc"] / 2.0,
               "journal", "journal")
        v.rect(-s["l_couple"], -s["d_in"] / 2.0, 0.0, s["d_in"] / 2.0,
               "plate_fill", "stub", width=2)
        # output carrier on the far face: plate and pins through the disc
        v.rect(disc_t + pin_gap, -car["plate_r"] * 0.55,
               disc_t + pin_gap + plate_w * 1.6, car["plate_r"] * 0.55,
               "plate_fill", "plate_edge", width=2)
        for sign in (1.0, -1.0):
            v.rect(0.0, sign * d.Rd - d.r_pin, disc_t + pin_gap,
                   sign * d.Rd + d.r_pin, "stub", "stub")
        # both axes, dash-dot, and the e offset between them
        v.line(-s["l_couple"] - 3.0, 0.0, disc_t + pin_gap + 4.0, 0.0,
               "envelope", dash=(6, 3))
        v.line(-2.0, e, disc_t + 3.0, e, "envelope", dash=(6, 3))
        dim_x = -s["l_couple"] - 1.5
        a = v.xy(dim_x, 0.0)
        b = v.xy(dim_x, e)
        v.c.create_line(a[0], a[1], b[0], b[1], fill=v.color("envelope"),
                        arrow="both")
        v.text(a[0] - 4, (a[1] + b[1]) / 2.0,
               "e = {:.2f}".format(e), "callout", anchor="e", size=8)

    def callouts(mid):
        v.callout(-s["l_couple"] * 0.5, -s["d_in"] / 2.0, "left", mid - 90,
                  "diagram_stub", "stub")
        v.callout((plate_x1 - plate_w + plate_x1) / 2.0, pp["bore_r"],
                  "left", mid - 20, "diagram_pinplate_bore", "plate_edge")
        v.callout((disc_t + ring_ext) / 2.0, (s_span + r_out) / 2.0,
                  "left", mid + 50, "diagram_ring_annulus", "stub")
        v.callout(disc_t / 2.0, e + (d.bore_r + prof_r) / 2.0, "right",
                  mid - 90, "diagram_disc_profile", "profile")
        v.callout(disc_t / 2.0, e + s["d_ecc"] / 4.0, "right", mid - 20,
                  "diagram_journal", "journal")
        v.callout(disc_t / 2.0, e + (s["d_ecc"] / 2.0 + d.bore_r) / 2.0,
                  "right", mid + 50, "diagram_bearing_ref", "bearing")
        v.callout(disc_t + pin_gap + plate_w * 0.8, d.Rd + d.r_pin,
                  "right", mid + 110, "diagram_carrier_pins", "stub")

    x_left = min(-s["l_couple"], plate_x1 - plate_w) - 3.0
    x_right = max(disc_t + pin_gap + plate_w * 1.6, car["plate_r"] * 0.55)
    half_w = max(-x_left, x_right) + 3.0
    v.fit(half_w, r_out + 5.0)
    painter()
    callouts(v.h / 2.0)
    v.note("diagram_assembly_note")


_VIEWS = {
    "disc": lambda v, p: _draw_disc(v, disc=1),
    "disc_1": lambda v, p: _draw_disc(v, disc=1),
    "disc_2": lambda v, p: _draw_disc(v, disc=2),
    "ring": lambda v, p: _draw_ring(v),
    "carrier": lambda v, p: _draw_carrier(v),
    "pinplate": lambda v, p: _draw_pinplate(v),
    "shaft": _draw_shaft,
    "assembly": _draw_assembly,
}


def draw_part(canvas, design, parts_dict, view, lang):
    """Draw one annotated part diagram (or the assembly section) with the
    live values of the design on screen."""
    canvas.delete("all")
    v = _View(canvas, design, lang)
    v.plate_r = parts_dict["pin_plate"]["plate_r"]
    v.pin_r = parts_dict["pin_plate"]["pin_r"]
    v.bore_r = parts_dict["pin_plate"]["bore_r"]
    _VIEWS[view](v, parts_dict)
