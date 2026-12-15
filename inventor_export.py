"""Inventor snippet generator: iLogic/VBA body that draws the disc.

generate_inventor_snippet(design) returns a body meant to be pasted into
an iLogic rule (VB.NET: plain object assignment, no Set) or, for VBA
users, into a self-declared procedure after re-adding VBA's object
assignment rules. It chains the profile polygon with
SketchLines.AddByTwoPoints over TransientGeometry.CreatePoint2d literals
and adds the pitch, envelope, output and output-pin circles with
SketchCircles.AddByCenterRadius, plus the Zp roller circles riding the
fixed ring (the DXF's PINS layer and the on-screen schematic).

Same subsampling as the Fusion generator: at most 400 points, first point
always kept, loop closed by joining the last point back to the first.
"""
from __future__ import annotations

import math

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


def _part_circle_lines(design, part, T_in, coupling_reserve):
    """Coupling-table comments plus one AddByCenterRadius call per circle
    of the part's front view."""
    if part == "shaft":
        out = parts.require_exportable_shaft(design, T_in, coupling_reserve)
        s = out["shaft"]
        circles = [(0.0, 0.0, design.hole_r),
                   (s["offset"], 0.0, s["d_ecc"] / 2.0),
                   (0.0, 0.0, s["d_in"] / 2.0)]
        coupling = out["coupling"]
    else:
        out = parts.build_parts(design, T_in, coupling_reserve=coupling_reserve)
        if part == "ring":
            circles = [(0.0, 0.0, design.R + design.Rr),
                       (0.0, 0.0, design.D_max / 2.0)]
            for j in range(design.Zp):
                a = 2.0 * math.pi * j / design.Zp
                circles.append((design.R * math.cos(a),
                                design.R * math.sin(a), 0.6 * design.Rr))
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
                              coupling_reserve=None):
    """Return the iLogic/VBA snippet for the design as a string.

    part="disc" keeps the historical full-disc snippet; "ring", "carrier"
    and "shaft" return one transmission part as front-view circles with
    the coupling table as comments.
    """
    if part != "disc":
        head = _HEADER.format(i_real=design.i_real, zc=design.Zc)
        return head + "\n".join(
            _part_circle_lines(design, part, T_in, coupling_reserve)) + "\n"
    step = max(1, math.ceil(len(design.profile) / 400))
    pts = design.profile[::step]
    lines = [_HEADER.format(i_real=design.i_real, zc=design.Zc)]
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        lines.append(
            "Call sk.SketchLines.AddByTwoPoints("
            "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM), "
            "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM))".format(
                x1, y1, x2, y2))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.R))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.D_max / 2.0))
    lines.append("' eccentric bearing bore in the disc")
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.hole_r))
    lines.append("' rollers on the fixed ring")
    for j in range(design.Zp):
        a = 2.0 * math.pi * j / design.Zp
        lines.append(
            "Call sk.SketchCircles.AddByCenterRadius("
            "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM), {:.6f} * MM)".format(
                design.R * math.cos(a), design.R * math.sin(a),
                design.Rr))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM),"
                 " {:.6f} * MM)"
                 .format(design.Rd))
    for j in range(design.Z_out):
        a = 2.0 * math.pi * j / design.Z_out
        lines.append(
            "Call sk.SketchCircles.AddByCenterRadius("
            "tg.CreatePoint2d({:.6f} * MM, {:.6f} * MM), {:.6f} * MM)".format(
                design.Rd * math.cos(a), design.Rd * math.sin(a),
                design.hole_r))
    return "\n".join(lines) + "\n"
