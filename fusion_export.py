"""Fusion 360 script generator: pastes the profile straight into a sketch.

generate_fusion_script(design) returns a complete Fusion 360 API script
(Python 3, the Scripts and Add-Ins editor runs it verbatim). The disc
profile is embedded as coordinate literals and drawn as one fitted
spline; the pitch, envelope and output circles travel on the same sketch
as construction references, plus the Zp roller circles on the fixed ring
(the DXF's PINS layer) and the output pin holes. The spline is left open
on purpose - Fusion fits a closed loop poorly through hundreds of
points, so the profile ships open and the user closes it in CAD (or
extrudes the DXF path).

The point list is subsampled to at most 400 points to keep the generated
script light; the first point always survives so the test anchor and the
visual shape match the full profile.
"""
from __future__ import annotations

import math

import i18n
import parts

_TEMPLATE = """import adsk.core, adsk.fusion, traceback

# Cycloidal reducer disc - i = {i_real:.4f}, Zc = {zc} lobes.
# Millimeters, Y up. Profile spline is open; close it in CAD to extrude.
# Fusion's API measures in centimeters: MM converts the mm values below.
MM = 0.1
PROFILE = [
    {profile},
]
PITCH_R = {pitch_r:.6f}
ENVELOPE_R = {envelope_r:.6f}
OUTPUT_R = {output_r:.6f}
BORE_R = {bore_r:.6f}
PIN_HOLES = [
    {holes},
]
ROLLERS = [
    {rollers},
]


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        sketch = root.sketches.add(root.xYConstructionPlane)
        curves = sketch.sketchCurves
        points = adsk.core.ObjectCollection.create()
        for x, y in PROFILE:
            points.add(adsk.core.Point3D.create(x * MM, y * MM, 0.0))
        curves.sketchFittedSplines.add(points)
        center = adsk.core.Point3D.create(0.0, 0.0, 0.0)
        circles = curves.sketchCircles
        circles.addByCenterRadius(center, PITCH_R * MM)
        circles.addByCenterRadius(center, ENVELOPE_R * MM)
        circles.addByCenterRadius(center, OUTPUT_R * MM)
        circles.addByCenterRadius(center, BORE_R * MM)
        for x, y, r in PIN_HOLES:
            circles.addByCenterRadius(
                adsk.core.Point3D.create(x * MM, y * MM, 0.0), r * MM)
        for x, y, r in ROLLERS:
            circles.addByCenterRadius(
                adsk.core.Point3D.create(x * MM, y * MM, 0.0), r * MM)
    except:
        if ui:
            ui.messageBox('Script failed: ' + traceback.format_exc())
"""


_PART_TEMPLATE = """import adsk.core, adsk.fusion, traceback

# Cycloidal reducer {part_name} - i = {i_real:.4f}, Zc = {zc} lobes.
# Millimeters, Y up. Front view of this transmission part; the coupling
# table below states every matching dimension.
{coupling}
# Fusion's API measures in centimeters: MM converts the mm values below.
MM = 0.1
CIRCLES = [
{circles}
]

def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        sketch = root.sketches.add(root.xYConstructionPlane)
        curves = sketch.sketchCurves
        circles = curves.sketchCircles
{calls}
    except:
        if ui:
            ui.messageBox('Script failed: ' + traceback.format_exc())
"""


def _part_geometry(design, part, T_in, coupling_reserve):
    """(front-view circles, coupling table rows) for one part."""
    if part == "shaft":
        out = parts.require_exportable_shaft(design, T_in, coupling_reserve)
        s = out["shaft"]
        return ([(0.0, 0.0, design.hole_r),
                 (s["offset"], 0.0, s["d_ecc"] / 2.0),
                 (0.0, 0.0, s["d_in"] / 2.0)], out["coupling"])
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
    return circles, out["coupling"]


def generate_fusion_script(design, part="disc", T_in=None,
                           coupling_reserve=None):
    """Return the Fusion 360 API script for the design as a string.

    part="disc" keeps the historical full-disc script; "ring", "carrier"
    and "shaft" return one transmission part as front-view circles with
    the coupling table as comments. The shaft refuses to export without
    a torque, without an eccentric stage, or while a coupling check fails.
    """
    if part != "disc":
        circles, coupling_rows = _part_geometry(design, part, T_in,
                                                coupling_reserve)
        data = "\n".join("    ({:.6f}, {:.6f}, {:.6f}),".format(x, y, r)
                         for x, y, r in circles)
        calls = "\n".join(
            "        circles.addByCenterRadius("
            "adsk.core.Point3D.create({:.6f} * MM, {:.6f} * MM, 0.0),"
            " {:.6f} * MM)"
            .format(x, y, r) for x, y, r in circles)
        coupling = "\n".join("# Coupling: " + i18n.t(key, "en", **values)
                             for key, values in coupling_rows) + "\n"
        return _PART_TEMPLATE.format(
            part_name=i18n.t("part_" + part, "en"), i_real=design.i_real,
            zc=design.Zc, circles=data, calls=calls, coupling=coupling)
    step = max(1, math.ceil(len(design.profile) / 400))
    profile = ",\n    ".join("({:.6f}, {:.6f})".format(x, y)
                             for x, y in design.profile[::step])
    holes = ",\n    ".join(
        "({:.6f}, {:.6f}, {:.6f})".format(
            design.Rd * math.cos(2.0 * math.pi * j / design.Z_out),
            design.Rd * math.sin(2.0 * math.pi * j / design.Z_out),
            design.hole_r)
        for j in range(design.Z_out))
    rollers = ",\n    ".join(
        "({:.6f}, {:.6f}, {:.6f})".format(
            design.R * math.cos(2.0 * math.pi * j / design.Zp),
            design.R * math.sin(2.0 * math.pi * j / design.Zp),
            design.Rr)
        for j in range(design.Zp))
    return _TEMPLATE.format(profile=profile, holes=holes, rollers=rollers,
                            i_real=design.i_real, zc=design.Zc,
                            pitch_r=design.R, envelope_r=design.D_max / 2.0,
                            output_r=design.Rd, bore_r=design.hole_r)
