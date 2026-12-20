"""Transmission parts around the cycloid disc: eccentric input shaft,
output carrier and fixed ring housing, sized from the input torque.

Pure geometry + coupling checks; reads cycloid.Design, never modifies it.
The shaft is only produced when an input torque is given and the design
actually has an eccentric stage (single stage, or an RV with a front).
The coupling is left to the user: the shaft ends in a plain coaxial stub
long enough to fit one, and the coupling table states every dimension
the user needs (disc bore, bearing seat, journal, stub).
"""

import math

import cycloid

# Allowable shear stress for the input shaft / eccentric journal (MPa).
SHAFT_TAU_ALLOW = 40.0

_C_BEAR_MIN = 1.5      # minimum radial wall of the eccentric bearing (mm)
_DIRECT_FIT_DIAMETRAL = 0.2   # running clearance of a direct journal seat (mm, on diameter)
_L_COUPLE_MIN = 10.0   # minimum reserved coupling length (mm)
_L_ECC_MIN = 1.0       # minimum journal length override (mm)


def _shaft_diameter(T_ecc):
    """Solid-shaft diameter (mm) for a torque T_ecc in N*m at tau_allow."""
    T_nmm = T_ecc * 1000.0
    return (16.0 * T_nmm / (math.pi * SHAFT_TAU_ALLOW)) ** (1.0 / 3.0)


def shaft_sizes(design, T_in, c_bear=None, l_ecc=None, coupling_reserve=None,
                n_discs=1, d_shaft_hole=None):
    """Eccentric input shaft dimensions (mm, N*m) for a cycloid Design.

    T_ecc is the input torque seen by the eccentric stage: T_in for a
    single stage, T_in * i1_real when the design has an RV front stage.
    T_in must be a positive finite number; anything else is invalid input.
    """
    if n_discs not in (1, 2):
        raise ValueError("n_discs must be 1 or 2")
    T_in = float(T_in)
    if not math.isfinite(T_in) or T_in <= 0.0:
        raise ValueError("input torque must be a positive finite number")
    d_hole = None
    if d_shaft_hole is not None:
        d_hole = float(d_shaft_hole)
        if not math.isfinite(d_hole) or d_hole <= 0.0:
            raise ValueError(
                "input shaft hole diameter must be a positive finite number")
    front = getattr(design, "front", None)
    T_ecc = T_in if front is None else T_in * float(front["i1_real"])
    d_in = _shaft_diameter(T_ecc)
    if not math.isfinite(d_in) or d_in <= 0.0:
        raise ValueError("input torque is too large to size a shaft")
    # Seat modes: a real eccentric bearing (journal machined to its ID),
    # a direct journal in the bore with running clearance, or the legacy
    # explicit c_bear wall. Grown to the torsion minimum when demanded.
    if getattr(design, "bearing_seat", None) == "eccentric":
        d_ecc = float(design.bearing_id)
        c = (float(design.bearing_od) - d_ecc) / 2.0
        bore_limit = 2.0 * design.bore_r
    elif c_bear is not None:
        c = max(float(c_bear), _C_BEAR_MIN)
        d_ecc = max(2.0 * design.bore_r - 2.0 * c, d_in)
        bore_limit = 2.0 * design.bore_r - 2.0 * c
    else:
        d_ecc = max(2.0 * design.bore_r - _DIRECT_FIT_DIAMETRAL, d_in)
        c = max(design.bore_r - d_ecc / 2.0, 0.0)
        bore_limit = 2.0 * design.bore_r - _DIRECT_FIT_DIAMETRAL
    if l_ecc is None:
        length = d_ecc
    else:
        length = max(float(l_ecc), _L_ECC_MIN)
    if coupling_reserve is None:
        l_couple = max(_L_COUPLE_MIN, 1.5 * d_in)
    else:
        l_couple = max(float(coupling_reserve), _L_COUPLE_MIN)
    journals = [(design.e, 0.0, d_ecc / 2.0)]
    if n_discs == 2:
        journals.append((-design.e, 0.0, d_ecc / 2.0))
    return {"T_ecc": T_ecc, "d_in": d_in, "d_ecc": d_ecc, "c_bear": c,
            "bore_limit": bore_limit,
            "l_ecc": length, "l_couple": l_couple, "offset": design.e,
            "n_discs": n_discs, "journals": journals, "d_hole": d_hole}


def _carrier(design):
    pins = []
    for k in range(design.Z_out):
        a = 2.0 * math.pi * k / design.Z_out
        pins.append((design.Rd * math.cos(a), design.Rd * math.sin(a),
                     design.r_pin))
    return {"plate_r": design.Rd + design.r_pin + design.t_rim,
            "hole_r": design.Rd / 3.0,
            "pin_r": design.r_pin, "pin_circle_r": design.Rd,
            "pins": pins}


def _ring(design):
    pin_r = 0.6 * design.Rr
    pins = []
    rollers = []
    for k in range(design.Zp):
        a = 2.0 * math.pi * k / design.Zp
        x = design.R * math.cos(a)
        y = design.R * math.sin(a)
        pins.append((x, y, pin_r))
        rollers.append((x, y, design.Rr))
    return {"inner_r": design.R + design.Rr,
            "outer_r": design.D_max * design.scale / 2.0,
            "pin_r": pin_r, "pin_r_pos": design.R, "pins": pins,
            "roller_r": design.Rr, "roller_pos": design.R, "rollers": rollers}


def _pin_plate(design):
    """Plate that carries the ring's rollers: same pin-plate construction
    as the output carrier, bolted to the ring's face. Its central bore
    clears the orbiting disc (the disc bore envelope swept by e)."""
    pin_r = 0.6 * design.Rr
    pins = []
    for k in range(design.Zp):
        a = 2.0 * math.pi * k / design.Zp
        pins.append((design.R * math.cos(a), design.R * math.sin(a), pin_r))
    return {"plate_r": design.R + pin_r + design.t_rim,
            "bore_r": design.bore_r + design.e,
            "pin_r": pin_r, "pin_r_pos": design.R, "pins": pins}


def _coupling_table(design, shaft):
    """(key, values) rows the UI and every export attach to each part."""
    rows = [("coupling_bore", {"d": 2.0 * design.bore_r, "r": design.bore_r})]
    if shaft is not None:
        if getattr(design, "bearing_seat", None) == "eccentric":
            rows.append(("coupling_bearing",
                         {"idd": float(design.bearing_id),
                          "od": float(design.bearing_od),
                          "w": shaft["l_ecc"]}))
        if shaft.get("n_discs", 1) == 2:
            rows.append(("coupling_journal_dual",
                         {"d": shaft["d_ecc"], "e": shaft["offset"]}))
        else:
            rows.append(("coupling_journal",
                         {"d": shaft["d_ecc"], "e": shaft["offset"]}))
        rows.append(("coupling_stub",
                     {"d": shaft["d_in"], "l": shaft["l_couple"]}))
        if shaft.get("d_hole") is not None:
            rows.append(("coupling_shaft_hole", {"d": shaft["d_hole"]}))
    # Roller dimensions for the fixed ring export
    rows.append(("coupling_roller",
                 {"d": 2.0 * design.Rr, "r": design.Rr, "pcd": design.R}))
    rows.append(("coupling_roller_pin",
                 {"d": 2.0 * 0.6 * design.Rr, "pcd": design.R}))
    return rows


def _bushing_checks(design):
    """Output-pin bushing checks (only with an output_pins bearing).

    The pin orbits inside the disc hole by e, so the bushing radial
    play must cover e or the pin jams; the hole must also fit the disc.
    """
    if getattr(design, "bearing_seat", None) != "output_pins":
        return []
    play = design.hole_r - design.r_pin
    room = design.R - design.e - design.Rr - 2.0
    return [
        cycloid.CheckResult(
            "bushing_clear", play >= design.e - 1e-9,
            {"play": play, "e": design.e}),
        cycloid.CheckResult(
            "bushing_fit",
            design.Rd + design.hole_r <= room + 1e-9,
            {"d_hole": 2.0 * design.hole_r, "rd": design.Rd,
             "room": room}),
    ]


def _shaft_checks(design, shaft):
    T_nmm = shaft["T_ecc"] * 1000.0
    tau = 16.0 * T_nmm / (math.pi * shaft["d_ecc"] ** 3)
    checks = []
    if getattr(design, "bearing_seat", None) == "eccentric":
        checks.append(cycloid.CheckResult(
            "bearing_fit",
            float(design.bearing_od) <= 2.0 * design.bore_r + 1e-9,
            {"d_od": float(design.bearing_od),
             "d_bore": 2.0 * design.bore_r}))
    else:
        checks.append(cycloid.CheckResult(
            "bore_fit",
            shaft["d_ecc"] <= shaft["bore_limit"] + 1e-9,
            {"d_ecc": shaft["d_ecc"], "d_bore": 2.0 * design.bore_r,
             "c_bear": shaft["c_bear"]}))
    checks.append(cycloid.CheckResult(
        "journal_covers",
        shaft["d_ecc"] >= shaft["d_in"] - 1e-9,
        {"d_ecc": shaft["d_ecc"], "d_in": shaft["d_in"]}))
    checks.append(cycloid.CheckResult(
        "journal_torsion", tau <= SHAFT_TAU_ALLOW + 1e-9,
        {"tau": tau, "tau_allow": SHAFT_TAU_ALLOW}))
    if shaft.get("d_hole") is not None:
        checks.append(cycloid.CheckResult(
            "shaft_hole_fit",
            shaft["d_hole"] < shaft["d_in"] - 1e-9,
            {"d_hole": shaft["d_hole"], "d_in": shaft["d_in"]}))
    return checks


_GUIDANCE_KEY = {
    "bearing_fit": ("guidance_bearing_fit",
                    lambda c, s: {"d_od": c.values["d_od"],
                                  "d_bore": c.values["d_bore"]}),
    "bushing_clear": ("guidance_bushing_clear",
                      lambda c, s: {"play": c.values["play"],
                                    "e": c.values["e"]}),
    "bushing_fit": ("guidance_bushing_fit",
                    lambda c, s: {"d_hole": c.values["d_hole"],
                                  "rd": c.values["rd"],
                                  "room": c.values["room"]}),
    "bore_fit": ("guidance_bore_fit",
                 lambda c, s: {"d_bore": c.values["d_bore"],
                               "d_ecc": c.values["d_ecc"]}),
    "journal_covers": ("guidance_journal_small",
                       lambda c, s: {"d_in": c.values["d_in"],
                                     "d_ecc": c.values["d_ecc"]}),
    "journal_torsion": ("guidance_journal_torsion",
                        lambda c, s: {"tau": c.values["tau"],
                                      "tau_allow": c.values["tau_allow"]}),
    "shaft_hole_fit": ("guidance_shaft_hole_fit",
                       lambda c, s: {"d_hole": c.values["d_hole"],
                                     "d_in": c.values["d_in"]}),
}


def require_exportable_shaft(design, T_in, coupling_reserve=None, n_discs=1,
                             d_shaft_hole=None):
    """build_parts plus the export guards for the eccentric shaft.

    Raises ValueError when no shaft can be exported: without a torque,
    without an eccentric stage (an infeasible RV has front None), or
    while any coupling check fails — an un-assemblable shaft is never
    written to a file.
    """
    if T_in is None:
        raise ValueError("exporting the eccentric shaft needs a positive "
                         "input torque (Advanced)")
    if not math.isfinite(float(T_in)):
        raise ValueError("input torque must be a positive finite number")
    out = build_parts(design, T_in, coupling_reserve=coupling_reserve,
                      n_discs=n_discs, d_shaft_hole=d_shaft_hole)
    if out["shaft"] is None:
        raise ValueError("this design has no eccentric stage: "
                         "no shaft to export")
    failed = [c.key for c in out["checks"] if not c.passed]
    if failed:
        raise ValueError("the eccentric shaft fails " + ", ".join(failed)
                         + ": fix the input torque or the design before "
                         "exporting it")
    return out


def build_parts(design, T_in=None, coupling_reserve=None, c_bear=None,
                l_ecc=None, n_discs=1, d_shaft_hole=None):
    """All transmission parts for a cycloid Design.

    Returns {"shaft", "carrier", "ring", "checks", "coupling", "guidance"}.
    Without T_in (or without an eccentric stage) the shaft is None and the
    checks empty; carrier and ring never depend on the torque.
    """
    if n_discs not in (1, 2):
        raise ValueError("n_discs must be 1 or 2")
    has_stage = getattr(design, "front", None) is not None or \
        getattr(design, "kind", "") == "cycloid"
    shaft = None
    checks = []
    guidance = []
    if T_in is not None and math.isfinite(float(T_in)) and has_stage:
        shaft = shaft_sizes(design, float(T_in), c_bear=c_bear,
                            l_ecc=l_ecc, coupling_reserve=coupling_reserve,
                            n_discs=n_discs, d_shaft_hole=d_shaft_hole)
        checks = _shaft_checks(design, shaft)
        for check in checks:
            if not check.passed and check.key in _GUIDANCE_KEY:
                key, values = _GUIDANCE_KEY[check.key]
                guidance.append((key, values(check, shaft)))
    extra = _bushing_checks(design)
    checks = checks + extra
    for check in extra:
        if not check.passed and check.key in _GUIDANCE_KEY:
            key, values = _GUIDANCE_KEY[check.key]
            guidance.append((key, values(check, shaft)))
    return {"shaft": shaft, "carrier": _carrier(design), "ring": _ring(design),
            "pin_plate": _pin_plate(design),
            "checks": checks, "coupling": _coupling_table(design, shaft),
            "guidance": guidance}
