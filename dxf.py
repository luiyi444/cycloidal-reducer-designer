"""DXF R12 ASCII export of a design, plus a minimal reader for the tests.

Millimeters, Y up. Every transmission part is its own file: the disc is a
closed high-resolution POLYLINE on PROFILE plus its BORE and OUTPUT
holes, and the ring, carrier, pin plate and shaft carry only their own
geometry, so nothing of the ring gear or its pins rides inside the disc
sketch.
"""
from __future__ import annotations

import math

import cycloid
import i18n
import parts

LAYERS = ("PROFILE", "OUTPUT", "BORE")

_PART_LAYERS = {
    "ring": ("RING", "RINGPINS", "ROLLERS"),
    "carrier": ("CARRIER", "CARRIERPINS"),
    "pinplate": ("PINPLATE", "PINPLATEPINS"),
    "shaft": ("SHAFT", "JOURNAL", "BEARING"),
}


def _pairs(out, *code_value):
    for i in range(0, len(code_value), 2):
        out.append(str(code_value[i]))
        out.append(code_value[i + 1])


def _circle(out, layer, x, y, r):
    _pairs(out, 0, "CIRCLE", 8, layer,
           10, "%.6f" % x, 20, "%.6f" % y, 40, "%.6f" % r)


def _line(out, layer, x1, y1, x2, y2):
    _pairs(out, 0, "LINE", 8, layer,
           10, "%.6f" % x1, 20, "%.6f" % y1, 11, "%.6f" % x2, 21, "%.6f" % y2)


def _rect(out, layer, x1, y1, x2, y2):
    _line(out, layer, x1, y1, x2, y1)
    _line(out, layer, x2, y1, x2, y2)
    _line(out, layer, x2, y2, x1, y2)
    _line(out, layer, x1, y2, x1, y1)


def write_dxf(path, design, part="disc", T_in=None, coupling_reserve=None,
              n_discs=1, d_shaft_hole=None):
    """Write the design as DXF R12 ASCII (mm).

    part="disc" / "disc_1" / "disc_2" write the disc (disc_2 rotates
    output holes by 180/(Zp-1) deg); "ring", "carrier", "pinplate" and
    "shaft" write only that transmission part, with the coupling table
    attached as 999 comments. The shaft refuses to export without a
    torque, without an eccentric stage, or while a coupling check fails.
    """
    if part in ("disc", "disc_1", "disc_2"):
        _write_disc(path, design, disc=2 if part == "disc_2" else 1)
        return
    if part not in _PART_LAYERS:
        raise ValueError("unknown part: {}".format(part))
    _write_part(path, design, part, T_in, coupling_reserve, n_discs,
                d_shaft_hole)


def _write_disc(path, design, disc=1):
    out = []
    _pairs(out, 0, "SECTION", 2, "HEADER")
    _pairs(out, 9, "$ACADVER", 1, "AC1009")
    _pairs(out, 9, "$INSUNITS", 70, "4")
    _pairs(out, 0, "ENDSEC")

    _pairs(out, 0, "SECTION", 2, "TABLES")
    _pairs(out, 0, "TABLE", 2, "LAYER", 70, str(len(LAYERS)))
    for layer in LAYERS:
        _pairs(out, 0, "LAYER", 2, layer, 70, "0", 62, "7", 6, "CONTINUOUS")
    _pairs(out, 0, "ENDTAB", 0, "ENDSEC")

    _pairs(out, 0, "SECTION", 2, "ENTITIES")

    _pairs(out, 0, "POLYLINE", 8, "PROFILE", 66, "1", 70, "1")
    for x, y in cycloid.export_profile(design):
        _pairs(out, 0, "VERTEX", 8, "PROFILE",
               10, "%.6f" % x, 20, "%.6f" % y)
    _pairs(out, 0, "SEQEND", 8, "PROFILE")

    _circle(out, "BORE", 0.0, 0.0, design.bore_r)
    _circle(out, "OUTPUT", 0.0, 0.0, design.Rd)
    for a in cycloid.output_hole_angles(design, disc=disc):
        _circle(out, "OUTPUT", design.Rd * math.cos(a),
                design.Rd * math.sin(a), design.hole_r)

    _pairs(out, 0, "ENDSEC", 0, "EOF")
    with open(path, "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


def _write_part(path, design, part, T_in, coupling_reserve, n_discs=1,
                d_shaft_hole=None):
    """One transmission part: front view (mm, Y up), side view at the
    right of it (x from D_max*scale), coupling table as 999 comments."""
    if part == "shaft":
        p = parts.require_exportable_shaft(
            design, T_in, coupling_reserve, n_discs=n_discs,
            d_shaft_hole=d_shaft_hole)
    else:
        p = parts.build_parts(design, T_in, coupling_reserve=coupling_reserve,
                              n_discs=n_discs, d_shaft_hole=d_shaft_hole)
    out = []
    _pairs(out, 0, "SECTION", 2, "HEADER")
    _pairs(out, 9, "$ACADVER", 1, "AC1009")
    _pairs(out, 9, "$INSUNITS", 70, "4")
    _pairs(out, 0, "ENDSEC")

    layers = _PART_LAYERS[part]
    _pairs(out, 0, "SECTION", 2, "TABLES")
    _pairs(out, 0, "TABLE", 2, "LAYER", 70, str(len(layers)))
    for layer in layers:
        _pairs(out, 0, "LAYER", 2, layer, 70, "0", 62, "7", 6, "CONTINUOUS")
    _pairs(out, 0, "ENDTAB", 0, "ENDSEC")

    _pairs(out, 0, "SECTION", 2, "ENTITIES")

    if part == "ring":
        _circle(out, "RING", 0.0, 0.0, design.R + design.Rr)
        _circle(out, "RING", 0.0, 0.0, p["ring"]["outer_r"])
        for j in range(design.Zp):
            a = 2.0 * math.pi * j / design.Zp
            _circle(out, "RINGPINS", design.R * math.cos(a),
                    design.R * math.sin(a), 0.6 * design.Rr)
        # Roller circles (the actual rollers that contact the disc)
        for j in range(design.Zp):
            a = 2.0 * math.pi * j / design.Zp
            _circle(out, "ROLLERS", design.R * math.cos(a),
                    design.R * math.sin(a), design.Rr)
    elif part == "carrier":
        plate_r = design.Rd + design.r_pin + design.t_rim
        _circle(out, "CARRIER", 0.0, 0.0, plate_r)
        _circle(out, "CARRIER", 0.0, 0.0, design.Rd / 3.0)
        for j in range(design.Z_out):
            a = 2.0 * math.pi * j / design.Z_out
            _circle(out, "CARRIERPINS", design.Rd * math.cos(a),
                    design.Rd * math.sin(a), design.r_pin)
    elif part == "pinplate":
        pp = p["pin_plate"]
        _circle(out, "PINPLATE", 0.0, 0.0, pp["plate_r"])
        _circle(out, "PINPLATE", 0.0, 0.0, pp["bore_r"])
        for j in range(design.Zp):
            a = 2.0 * math.pi * j / design.Zp
            _circle(out, "PINPLATEPINS", design.R * math.cos(a),
                    design.R * math.sin(a), pp["pin_r"])
    else:
        shaft = p["shaft"]
        _circle(out, "BEARING", 0.0, 0.0, design.bore_r)
        for jx, jy, jr in shaft["journals"]:
            _circle(out, "JOURNAL", jx, jy, jr)
        _circle(out, "SHAFT", 0.0, 0.0, shaft["d_in"] / 2.0)
        if shaft.get("d_hole") is not None:
            _circle(out, "SHAFT", 0.0, 0.0, shaft["d_hole"] / 2.0)
        x0 = design.D_max * design.scale
        if shaft.get("n_discs", 1) == 2:
            e = shaft["offset"]
            _rect(out, "JOURNAL", x0, e - shaft["d_ecc"] / 2.0,
                  x0 + shaft["l_ecc"], e + shaft["d_ecc"] / 2.0)
            _rect(out, "JOURNAL", x0 + shaft["l_ecc"],
                  -e - shaft["d_ecc"] / 2.0,
                  x0 + 2.0 * shaft["l_ecc"], -e + shaft["d_ecc"] / 2.0)
            _rect(out, "SHAFT", x0 + 2.0 * shaft["l_ecc"],
                  -shaft["d_in"] / 2.0,
                  x0 + 2.0 * shaft["l_ecc"] + shaft["l_couple"],
                  shaft["d_in"] / 2.0)
        else:
            _rect(out, "JOURNAL", x0, -shaft["d_ecc"] / 2.0,
                  x0 + shaft["l_ecc"], shaft["d_ecc"] / 2.0)
            _rect(out, "SHAFT", x0 + shaft["l_ecc"], -shaft["d_in"] / 2.0,
                  x0 + shaft["l_ecc"] + shaft["l_couple"],
                  shaft["d_in"] / 2.0)

    _pairs(out, 0, "ENDSEC")
    for key, values in p["coupling"]:
        _pairs(out, 999, "Coupling: " + i18n.t(key, "en", **values))
    _pairs(out, 0, "EOF")
    with open(path, "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


def read_dxf(path):
    """Minimal code/value reader: layers, polylines and circles."""
    with open(path, encoding="ascii") as fh:
        lines = [ln.strip() for ln in fh.read().splitlines()]
    pairs = [(int(lines[i]), lines[i + 1]) for i in range(0, len(lines) - 1, 2)]
    layers, polylines, circles = [], {}, []
    entity = None             # entity type seen after the last 0 code
    layer = None
    poly_pt = None            # vertex accumulator [x, y]
    circle = None             # circle accumulator [layer, x, y, r]

    def flush_circle():
        if circle is not None and circle[0] is not None:
            circles.append((circle[0], circle[1], circle[2], circle[3]))

    for code, value in pairs:
        if code == 0:
            if entity == "VERTEX" and poly_pt is not None and layer:
                polylines.setdefault(layer, []).append(poly_pt)
            flush_circle()
            circle = None
            if value == "POLYLINE":
                entity, layer, poly_pt = "POLYLINE", None, None
            elif value == "VERTEX":
                entity, poly_pt = "VERTEX", None
            elif value == "CIRCLE":
                entity, circle = "CIRCLE", [None, 0.0, 0.0, 0.0]
            elif value == "LAYER":
                entity, layer = "LAYER", None
            else:
                entity = value
            continue
        if entity == "LAYER" and code == 2 and value not in layers:
            layers.append(value)
        elif entity in ("POLYLINE", "VERTEX") and code == 8:
            layer = value
        elif entity == "VERTEX" and code in (10, 20):
            if poly_pt is None:
                poly_pt = [0.0, 0.0]
            poly_pt[0 if code == 10 else 1] = float(value)
        elif entity == "CIRCLE" and circle is not None:
            if code == 8:
                circle[0] = value
            elif code == 10:
                circle[1] = float(value)
            elif code == 20:
                circle[2] = float(value)
            elif code == 40:
                circle[3] = float(value)
    flush_circle()
    return {"layers": layers, "polylines": polylines, "circles": circles}