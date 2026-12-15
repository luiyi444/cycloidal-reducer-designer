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

_HEADER = """' Cycloidal reducer disc - i = {i_real:.4f}, Zc = {zc} lobes.
' Millimeters, Y up. iLogic: paste this body into a rule. In VBA: wrap it
' in your own procedure and close it with End Sub, assigning objects the
' way VBA requires.
Dim tg = ThisApplication.TransientGeometry
Dim docDef = ThisApplication.ActiveDocument.ComponentDefinition
Dim sk = docDef.Sketches.Add(docDef.WorkPlanes.Item(3))
"""


def generate_inventor_snippet(design):
    """Return the iLogic/VBA snippet for the design as a string."""
    step = max(1, math.ceil(len(design.profile) / 400))
    pts = design.profile[::step]
    lines = [_HEADER.format(i_real=design.i_real, zc=design.Zc)]
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        lines.append(
            "Call sk.SketchLines.AddByTwoPoints("
            "tg.CreatePoint2d({:.6f}, {:.6f}), "
            "tg.CreatePoint2d({:.6f}, {:.6f}))".format(x1, y1, x2, y2))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000, 0.000000), {:.6f})"
                 .format(design.R))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000, 0.000000), {:.6f})"
                 .format(design.D_max / 2.0))
    lines.append("' rollers on the fixed ring")
    for j in range(design.Zp):
        a = 2.0 * math.pi * j / design.Zp
        lines.append(
            "Call sk.SketchCircles.AddByCenterRadius("
            "tg.CreatePoint2d({:.6f}, {:.6f}), {:.6f})".format(
                design.R * math.cos(a), design.R * math.sin(a),
                design.Rr))
    lines.append("Call sk.SketchCircles.AddByCenterRadius("
                 "tg.CreatePoint2d(0.000000, 0.000000), {:.6f})"
                 .format(design.Rd))
    for j in range(design.Z_out):
        a = 2.0 * math.pi * j / design.Z_out
        lines.append(
            "Call sk.SketchCircles.AddByCenterRadius("
            "tg.CreatePoint2d({:.6f}, {:.6f}), {:.6f})".format(
                design.Rd * math.cos(a), design.Rd * math.sin(a),
                design.hole_r))
    return "\n".join(lines) + "\n"
