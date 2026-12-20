"""Inventor snippet generator: iLogic/VBA body that draws the disc.

generate_inventor_snippet(design) returns a body meant to be pasted into
an iLogic rule (VB.NET: plain object assignment, no Set) or, for VBA
users, into a self-declared procedure after re-adding VBA's object
assignment rules. Like a gear tooth export, the disc arrives as ONE
Zc-th sector of its outer contour, drawn as a single fitted spline
through ~120 sample points: the user then makes a circular pattern of
that spline Zc times about the origin and the copies close into the
full profile. A spline through the whole 3000-point outline does not
survive Inventor's extrude. The spline goes through an ObjectCollection
of TransientGeometry.CreatePoint2d literals; the API name differs
across Inventor releases, so the body tries SketchSplines.Add first and
falls back to SketchSplinesFitted. The bore and output-pin circles are
drawn complete, with SketchCircles.AddByCenterRadius.
"""
from __future__ import annotations

import math

import cycloid
import i18n
import parts

_HEADER = """' Cycloidal reducer disc - i = {i_real:.4f}, Zc = {zc} lobes.
' Millimeters, Y up. iLogic: paste this body into a rule. In VBA: wrap it
' in your own procedure and close it with End Sub, assigning objects the
' way VBA requires.
Dim tg = ThisApplication.TransientGeometry
Dim docDef = ThisApplication.ActiveDocument.ComponentDefinition
Dim sk = docDef.Sketches.Add(docDef.WorkPlanes.Item(3))
' Inventor's internal length unit is the centimeter; every value below
' is millimeters and MM converts it at draw time.
Dim MM As Double = 0.1
"""


def _part_circle_lines(design, part, T_in, coupling_reserve, n_discs=1,
                       d_shaft_hole=None):
    """Coupling-table comments plus one AddByCenterRadius call per circle
    of the part's front view."""
    if part == "shaft":
        out = parts.require_exportable_shaft(
            design, T_in, coupling_reserve, n_discs=n_discs,
            d_shaft_hole=d_shaft_hole)
        s = out["shaft"]
        circles = [(0.0, 0.0, design.bore_r)]
        circles.extend(s["journals"])
        circles.append((0.0, 0.0, s["d_in"] / 2.0))
        if s.get("d_hole") is not None:
            circles.append((0.0, 0.0, s["d_hole"] / 2.0))
        coupling = out["coupling"]
    else:
        out = parts.build_parts(design, T_in, coupling_reserve=coupling_reserve,
                                n_discs=n_discs, d_shaft_hole=d_shaft_hole)
        if part == "ring":
            circles = [(0.0, 0.0, design.R + design.Rr),
                       (0.0, 0.0, out["ring"]["outer_r"])]
            for j in range(design.Zp):
                a = 2.0 * math.pi * j / design.Zp
                x = design.R * math.cos(a)
                y = design.R * math.sin(a)
                circles.append((x, y, 0.6 * design.Rr))    # RINGPINS
                circles.append((x, y, design.Rr))          # ROLLERS
        elif part == "carrier":
            circles = [(0.0, 0.0, design.Rd + design.r_pin + design.t_rim),
                       (0.0, 0.0, design.Rd / 3.0)]
            for j in range(design.Z_out):
                a = 2.0 * math.pi * j / design.Z_out
                circles.append((design.Rd * math.cos(a),
                                design.Rd * math.sin(a), design.r_pin))
        elif part == "pinplate":
            pp = out["pin_plate"]
            circles = [(0.0, 0.0, pp["plate_r"]), (0.0, 0.0, pp["bore_r"])]
            for j in range(design.Zp):
                a = 2.0 * math.pi * j / design.Zp
                circles.append((design.R * math.cos(a),
                                design.R * math.sin(a), pp["pin_r"]))
        else:
            raise ValueError("unknown part: {}".format(part))
        coupling = out["coupling"]
    lines = ["Call sk.SketchCircles.AddByCenterRadius("
             "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM), {:.6f} * MM)"
             .format(x, y, r)
             for x, y, r in circles]
    comments = ["' Coupling: " + i18n.t(key, "en", **values)
                for key, values in coupling]
    return comments + lines


def generate_inventor_snippet(design, part="disc", T_in=None,
                              coupling_reserve=None, n_discs=1,
                              d_shaft_hole=None):
    """Return the iLogic/VBA snippet for the design as a string.

    part="disc" / "disc_1" / "disc_2" return the disc snippet (disc_2
    rotates output holes by 180/(Zp-1) deg); "ring", "carrier",
    "pinplate" and "shaft" return one transmission part as front-view
    circles with the coupling table as comments.
    """
    if part not in ("disc", "disc_1", "disc_2"):
        head = _HEADER.format(i_real=design.i_real, zc=design.Zc)
        return head + "\n".join(
            _part_circle_lines(design, part, T_in, coupling_reserve,
                               n_discs=n_discs,
                               d_shaft_hole=d_shaft_hole)) + "\n"
    disc = 2 if part == "disc_2" else 1
    pts = cycloid.export_profile_sector(design)
    lines = [_HEADER.format(i_real=design.i_real, zc=design.Zc)]
    lines.append(
        "' one Zc-th sector of the disc profile as a single fitted"
        " spline")
    lines.append(
        "' circular-pattern this spline Zc = {} times about (0, 0),"
        .format(design.Zc))
    lines.append(
        "' 360 degrees total: the copies close into the full contour.")
    lines.append("Dim fitPts = ThisApplication.TransientObjects."
                 "CreateObjectCollection()")
    for x, y in pts:
        lines.append(
            "fitPts.Add(tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM))"
            .format(x, y))
    lines.append("Try")
    lines.append("    sk.SketchSplines.Add(fitPts)")
    lines.append("Catch")
    lines.append("    sk.SketchSplinesFitted.Add(fitPts)")
    lines.append("End Try")
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.Rd))
    lines.append("' eccentric bearing bore in the disc")
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.bore_r))
    for a in cycloid.output_hole_angles(design, disc=disc):
        lines.append(
            "Call sk.SketchCircles.AddByCenterRadius("
            "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM), {:.6f} * MM)".format(
                design.Rd * math.cos(a), design.Rd * math.sin(a),
                design.hole_r))
    return "\n".join(lines) + "\n"
