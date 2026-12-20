"""Calculation core of the cycloidal reducer calculator.

Pure, UI-free, standard library only: cycloidal disc profile geometry,
kinematics (ring fixed, eccentric input, disc output, i = Zc with
Zp = Zc + 1), design checks and the single-stage solver with
auto-sizing, alternatives and infeasibility guidance.

Implemented task by task in the working plan
(docs/superpowers/plans/, local and untracked).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import i18n


def _ray_capsule_entry(ux, uy, ax, ay, bx, by, rr):
    """Smallest t > 0 where the ray t*(ux, uy) enters the capsule around
    the segment AB with radius rr, or None.

    First contact with a capsule happens either on a cap disc (at A or B)
    or on one of the two side lines parallel to the segment; the entry is
    the smallest valid hit. Unlike disc-at-samples coverage, capsules keep
    the swept band connected for any rr > 0, however small.
    """
    dx, dy = bx - ax, by - ay
    seg2 = dx * dx + dy * dy
    if seg2 < 1e-18:
        proj = ax * ux + ay * uy
        if proj <= 0.0:
            return None
        miss2 = ax * ax + ay * ay - proj * proj
        reach2 = rr * rr - miss2
        if reach2 <= 0.0:
            return None
        t = proj - math.sqrt(reach2)
        return t if t > 0.0 else None
    best = None
    for px, py in ((ax, ay), (bx, by)):
        proj = px * ux + py * uy
        if proj <= 0.0:
            continue
        miss2 = px * px + py * py - proj * proj
        reach2 = rr * rr - miss2
        if reach2 <= 0.0:
            continue
        t = proj - math.sqrt(reach2)
        if t > 0.0 and (best is None or t < best):
            best = t
    inv = 1.0 / math.sqrt(seg2)
    nx, ny = -dy * inv, dx * inv
    un = ux * nx + uy * ny
    if abs(un) > 1e-12:
        an = ax * nx + ay * ny
        for offset in (rr, -rr):
            t = (an + offset) / un
            if t <= 0.0:
                continue
            s = ((t * ux - ax) * dx + (t * uy - ay) * dy) / seg2
            if 0.0 <= s <= 1.0 and (best is None or t < best):
                best = t
    return best


def profile_working(R, e, Zp, Rr, n=720):
    """Manufactured cycloidal profile: inner boundary of the region swept
    by the rollers (radius Rr riding the theoretical trochoid).

    Ray marching from the disc center against the capsules spanned by
    consecutive trochoid samples: the sweep stays connected for any
    roller radius, flanks come out as the normal offset of the trochoid
    and valley floors as roller-radius pockets, exactly as on a
    manufactured disc.
    """
    troch = profile_theoretical(R, e, Zp, n)
    two_pi = 2.0 * math.pi
    step = two_pi / n
    buckets = [[] for _ in range(n)]
    for k in range(n):
        ax, ay = troch[k]
        bx, by = troch[(k + 1) % n]
        for px, py in ((ax, ay), (bx, by)):
            r = math.hypot(px, py)
            if r <= Rr:
                span = n
            else:
                span = int((math.asin(Rr / r) + 2.0 * step) / step) + 1
            center = int((math.atan2(py, px) % two_pi) / step)
            for d in range(-span, span + 1):
                buckets[(center + d) % n].append(k)
    pts = []
    for m in range(n):
        theta = m * step
        ct, st = math.cos(theta), math.sin(theta)
        entry = None
        for k in buckets[m]:
            ax, ay = troch[k]
            bx, by = troch[(k + 1) % n]
            t = _ray_capsule_entry(ct, st, ax, ay, bx, by, Rr)
            if t is not None and (entry is None or t < entry):
                entry = t
        r = entry if entry is not None else 0.0
        pts.append((r * ct, r * st))
    return pts


def export_profile(design, per_lobe=120):
    """High-resolution profile for the CAD exports.

    The on-screen profile (720 points, ~29 per lobe) is light to compute
    and smooth on a canvas, but a sketch built from it shows facets when
    a CAD user zooms in. The exporters rebuild the profile with
    `per_lobe` points per lobe instead: for the reference case that is
    120 * 26 = 3120 points, chord sagitta below 0.1 um at D_max = 120.
    """
    n = min(max(int(per_lobe) * design.Zp, 720), 14400)
    return profile_working(design.R, design.e, design.Zp, design.Rr, n)


def output_hole_angles(design, disc=1):
    """Angular positions (radians) of the output pin holes for disc 1 or 2.

    In a 2-disc drive (180 deg opposed eccentrics), disc 2 keeps the same
    outer profile and rotates its output holes by 180 / (Zp - 1) degrees
    (= pi / Zc radians) so they align with the carrier pins.
    """
    if disc not in (1, 2):
        raise ValueError("disc must be 1 or 2")
    offset = 0.0 if disc == 1 else math.pi / design.Zc
    return [2.0 * math.pi * j / design.Z_out + offset
            for j in range(design.Z_out)]


def export_profile_sector(design, per_sector=120):
    """One Zc-th of the export profile, for circular-pattern workflows.

    The disc is exactly Zc-fold rotationally symmetric, so a CAD user can
    draw one sector and pattern it Zc times instead of fitting a spline
    through thousands of points (Inventor refuses to extrude sketches
    that heavy). The sector carries `per_sector` interior samples plus
    the exact rotation of its first point as the last one, so copies of
    the sector join with a zero-width seam.
    """
    n = min(max(120 * design.Zp, 720), 14400)
    full = profile_working(design.R, design.e, design.Zp, design.Rr, n)
    two_pi = 2.0 * math.pi
    step = two_pi / (design.Zc * per_sector)
    pts = []
    for j in range(per_sector):
        th = j * step
        k = th / two_pi * n
        k0 = int(k) % n
        k1 = (k0 + 1) % n
        frac = k - int(k)
        x0, y0 = full[k0]
        x1, y1 = full[k1]
        pts.append((x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac))
    # close the sector with the exact rotation of its first point, not
    # with an interpolated sample: patterned copies then share their
    # endpoints to the last digit
    c, s = math.cos(step * per_sector), math.sin(step * per_sector)
    x0, y0 = pts[0]
    pts.append((x0 * c - y0 * s, x0 * s + y0 * c))
    return pts


def _rollers_cover_center(R, e, Zp, Rr, n=720):
    """True when rollers of radius Rr reach the disc center along any part
    of the trochoid: the swept region then covers the center and no
    manufacturable profile exists.
    """
    troch = profile_theoretical(R, e, Zp, n)
    return min(math.hypot(x, y) for x, y in troch) <= Rr


def min_curvature_radius_body_side(R, e, Zp, n=720):
    """Classical undercut gate: smallest radius of curvature on the
    lobe-tip arcs of the theoretical trochoid.

    The roller radius must stay below this value for the flanks to keep
    their contact geometry (rho at the tip tau* = (2m+1)pi/Zc; analytic
    value R(1+k)^2/(1 + Zp*k) with k = e*Zp/R). Small self-intersections
    near the valley pockets are trimmed by the swept-region construction
    in profile_working and are not a defect.
    """
    pts = profile_theoretical(R, e, Zp, n)
    Zc = Zp - 1
    h = 2.0 * math.pi / n
    best = None
    for m in range(Zc):
        k = round((2 * m + 1) * n / (2.0 * Zc)) % n
        xp, yp = pts[(k + 1) % n]
        xm, ym = pts[(k - 1) % n]
        x, y = pts[k]
        x1 = (xp - xm) / (2.0 * h)
        y1 = (yp - ym) / (2.0 * h)
        x2 = (xp - 2.0 * x + xm) / (h * h)
        y2 = (yp - 2.0 * y + ym) / (h * h)
        cross = x1 * y2 - y1 * x2
        if cross <= 1e-12:
            continue
        length = math.hypot(x1, y1)
        if length < 1e-12:
            continue
        rho = length ** 3 / cross
        if best is None or rho < best:
            best = rho
    return best if best is not None else float("inf")


def _orient(a, b, c):
    v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if v > 1e-12:
        return 1
    if v < -1e-12:
        return -1
    return 0


def polygon_self_intersects(points, tol=1e-9):
    """True if the closed polygon has a proper self-intersection.

    O(n^2) with a bounding-box rejection; adjacent edges (including the
    wrap pair (0, n-1)) are skipped because they share an endpoint.
    """
    n = len(points)
    if n < 4:
        return False
    segs = [(points[i], points[(i + 1) % n]) for i in range(n)]
    boxes = [(min(a[0], b[0]) - tol, min(a[1], b[1]) - tol,
              max(a[0], b[0]) + tol, max(a[1], b[1]) + tol) for a, b in segs]
    for i in range(n):
        bi = boxes[i]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            bj = boxes[j]
            if bi[2] < bj[0] or bj[2] < bi[0] or bi[3] < bj[1] or bj[3] < bi[1]:
                continue
            (a, b), (c, d) = segs[i], segs[j]
            o1, o2 = _orient(a, b, c), _orient(a, b, d)
            o3, o4 = _orient(c, d, a), _orient(c, d, b)
            if o1 * o2 < 0 and o3 * o4 < 0:
                return True
    return False


def profile_theoretical(R, e, Zp, n=720):
    """Locus of the pin centers in the disc frame: the theoretical trochoid.

    Q(tau) = R*exp(i*tau) - e*exp(i*Zp*tau), tau in [0, 2*pi); the curve has
    Zp - 1 lobes, radius between R - e and R + e, and closes implicitly.
    """
    pts = []
    for k in range(n):
        tau = 2.0 * math.pi * k / n
        pts.append((R * math.cos(tau) - e * math.cos(Zp * tau),
                    R * math.sin(tau) - e * math.sin(Zp * tau)))
    return pts


CHECK_KEYS = ("ratio", "cusp", "undercut", "roller_overlap", "envelope",
              "output_fit", "output_clear")


@dataclass
class CheckResult:
    key: str
    passed: bool
    values: dict


def check_design(Zc, Zp, R, e, Rr, t_rim, D_max, i, tolerance_pct,
                 Z_out, Rd, r_pin, i_real=None, n=720):
    """Every design condition, individually.

    ratio: the real ratio (Zc for a single stage, or the override i_real
    for a compounded train); its deviation from the requested i must fit
    the tolerance.
    cusp: e*Zp > R keeps the trochoid clear of cusps.
    undercut: Rr below the tip-arc minimum curvature radius.
    roller_overlap: free gap R*sin(pi/Zp) - Rr between adjacent rollers.
    envelope: outside diameter 2*(R + Rr + t_rim) within D_max.
    output_fit: the output pin ring fits inside the disc with clearance.
    output_clear: adjacent output pins do not collide.
    """
    i_real = float(Zc) if i_real is None else float(i_real)
    dev_pct = abs(i_real - i) / i * 100.0 if i else float("inf")
    rho_min = min_curvature_radius_body_side(R, e, Zp, n)
    overlap_gap = R * math.sin(math.pi / Zp) - Rr
    d_ext = 2.0 * (R + Rr + t_rim)
    fit_need = Rd + r_pin + e
    fit_room = R - e - Rr - 2.0
    clear_have = 2.0 * Rd * math.sin(math.pi / Z_out)
    clear_need = 2.0 * r_pin + 1.0
    return [
        CheckResult("ratio", dev_pct <= tolerance_pct,
                    {"i_real": i_real, "i": i, "dev_pct": dev_pct,
                     "tolerance_pct": tolerance_pct}),
        CheckResult("cusp", e * Zp > R, {"ezp": e * Zp, "R": R}),
        CheckResult("undercut", Rr < rho_min, {"rho": rho_min, "rr": Rr}),
        CheckResult("roller_overlap", overlap_gap > 0.0,
                    {"gap": overlap_gap, "rr": Rr}),
        CheckResult("envelope", d_ext <= D_max,
                    {"d_ext": d_ext, "d_max": D_max}),
        CheckResult("output_fit", fit_need <= fit_room,
                    {"needed": fit_need, "available": fit_room}),
        CheckResult("output_clear", clear_have >= clear_need,
                    {"gap": clear_have, "needed": clear_need}),
    ]


_GUIDANCE_KEY = {
    "ratio": "guidance_ratio",
    "cusp": "guidance_cusp",
    "undercut": "guidance_undercut",
    "roller_overlap": "guidance_overlap",
    "envelope": "guidance_envelope",
    "output_fit": "guidance_output_fit",
    "output_clear": "guidance_output_clear",
}


def guidance_for(checks, language="es"):
    """One concrete change per failed check, in check order.

    Returns [{key, values}] where key names an i18n guidance_* sentence and
    values are its placeholders; the caller formats with i18n.t.
    """
    return [{"key": key, "values": dict(c.values)}
            for c in checks
            if not c.passed
            for key in (_GUIDANCE_KEY.get(c.key),) if key is not None]


def parse_number(text):
    """Parse a user-typed number accepting both '.' and ',' as decimal mark.

    Non-finite results ("1e999", "inf", "nan") raise ValueError: they are
    input garbage, not numbers the solver can work with.
    """
    value = float(str(text).strip().replace(",", "."))
    if not math.isfinite(value):
        raise ValueError("not a finite number: {}".format(str(text).strip()))
    return value


@dataclass
class Design:
    kind: str
    i: float
    D_max: float
    Zc: int
    Zp: int
    R: float
    e: float
    Rr: float
    t_rim: float
    D_ext: float
    Z_out: int
    Rd: float
    r_pin: float
    hole_r: float
    bore_r: float
    i_real: float
    dev_pct: float
    profile: list
    checks: list
    feasible: bool
    guidance: list
    alternatives: list
    front: object = None
    scale: float = 1.0
    bearing_seat: object = None
    bearing_id: object = None
    bearing_od: object = None


def auto_size(i, D_max):
    """Auto-sizing rules for a single stage (Diseño section of the plan).

    Returns a dict with Zc, Zp, t_rim, Z_out sized for the given ratio
    and maximum disc diameter. Users can override individual values via
    the solve_single keyword args.
    """
    Zc = int(max(6, min(87, round(i))))
    return {
        "Zc": Zc,
        "Zp": Zc + 1,
        "t_rim": max(3.0, 0.05 * D_max),
        "Z_out": max(6, min(12, Zc // 2)),
    }


def _size_stage(Zc, D_max, R=None, e=None, Rr=None, t_rim=None,
                Z_out=None, r_pin=None, Rd=None, bore_r=None, hole_r=None):
    """Diameters for a disc with Zc lobes inside D_max; None takes the rule.

    Rr follows the (possibly overridden) R so a manual envelope change keeps
    proportionally sized rollers.
    """
    base = auto_size(Zc, D_max)
    t_rim = base["t_rim"] if t_rim is None else t_rim
    R = (D_max / 2.0 - t_rim) / 1.08 if R is None else R
    Zp = Zc + 1
    e = max(1.0, 1.25 * R / Zp) if e is None else e
    if Rr is None:
        # physical caps: adjacent rollers and flank undercut; neither binds
        # below Zc ~ 35, where the plain 0.08*R rule already sits clear.
        Rr = min(0.08 * R,
                 0.9 * R * math.sin(math.pi / Zp),
                 0.9 * min_curvature_radius_body_side(R, e, Zp))
    Z_out = base["Z_out"] if Z_out is None else Z_out
    r_pin = max(2.0, 0.10 * R) if r_pin is None else r_pin
    Rd = 0.62 * (R - e) if Rd is None else Rd
    if bore_r is None:
        # Eccentric bearing seat: scales with the crank offset e (catalog
        # rule of thumb d_seat ~ 3..6 * e), never with the output pins.
        # hole_r below is only the OUTPUT hole radius (pin + e, the RV
        # clearance rule) and must stay independent of this bore.
        bore_r = max(3.0 * e, 2.0)
    hole_r = (r_pin + e) if hole_r is None else hole_r
    return {"Zc": Zc, "Zp": Zp, "R": R, "e": e, "Rr": Rr, "t_rim": t_rim,
            "Z_out": Z_out, "Rd": Rd, "r_pin": r_pin, "hole_r": hole_r,
            "bore_r": bore_r,
            "D_ext": 2.0 * (R + Rr + t_rim)}


def _scaled(size, scale):
    """A sized stage with every linear dimension times scale (1.0: as-is).

    Counts (Zc, Zp, Z_out) stay; hole_r and D_ext are derived, so they
    are recomputed from the scaled radii instead of scaled directly.
    """
    if scale == 1.0:
        return size
    out = dict(size)
    for key in ("R", "e", "Rr", "t_rim", "Rd", "r_pin", "bore_r"):
        out[key] *= scale
    out["hole_r"] = out["r_pin"] + out["e"]
    out["D_ext"] = 2.0 * (out["R"] + out["Rr"] + out["t_rim"])
    return out


def solve_single(i, D_max, scale=1.0, *, R=None, e=None, Rr=None, t_rim=None,
                 Z_out=None, r_pin=None, Rd=None, bore_r=None, hole_r=None,
                 bearing_seat=None, bearing_id=None, bearing_od=None,
                 tolerance_pct=5.0, n_alt=3, language="es"):
    """Solve one cycloidal stage: sizes, profile, checks, guidance, alts.

    scale: multiplies every linear dimension (R, e, Rr, t_rim, Rd,
    r_pin, bore) by this factor, so 0.5 gives a geometrically similar
    half-size drive with the same ratio and roller count. Default 1.0.

    bearing_seat/bearing_id/bearing_od: optional real bearing the user
    owns ("eccentric" between shaft and disc, "output_pins" bushings
    in the disc holes), diameters in mm. Bearing sizes are absolute:
    scale never shrinks them.
    """
    if not (math.isfinite(i) and i > 0.0):
        raise ValueError("i must be a finite number greater than zero")
    if not (math.isfinite(D_max) and D_max > 0.0):
        raise ValueError("D_max must be a finite number greater than zero")
    if not (math.isfinite(scale) and scale > 0.0):
        raise ValueError("scale must be a finite number greater than zero")
    if bearing_seat not in (None, "eccentric", "output_pins"):
        raise ValueError("bearing_seat must be 'eccentric', "
                         "'output_pins' or None")
    if bearing_seat is None:
        if bearing_id is not None or bearing_od is not None:
            raise ValueError("bearing diameters need a bearing_seat")
    else:
        if bearing_id is None or bearing_od is None:
            raise ValueError("bearing_seat needs bearing_id and bearing_od")
        bearing_id = float(bearing_id)
        bearing_od = float(bearing_od)
        if not (math.isfinite(bearing_id) and bearing_id > 0.0
                and math.isfinite(bearing_od) and bearing_od > 0.0):
            raise ValueError("bearing diameters must be finite and > 0")
        if bearing_od <= bearing_id:
            raise ValueError("bearing_od must exceed bearing_id")
    if Z_out is not None:
        # the pin count is an integer; a decimal keystroke must round,
        # not crash the parts stage with a float in range()
        Z_out = float(Z_out)
        if not math.isfinite(Z_out):
            raise ValueError("Z_out must be a finite number")
        Z_out = int(round(Z_out))
        if Z_out < 1:
            raise ValueError("Z_out must be at least 1")

    best = auto_size(i, D_max)["Zc"]
    size = _scaled(_size_stage(best, D_max, R=R, e=e, Rr=Rr, t_rim=t_rim,
                                Z_out=Z_out, r_pin=r_pin, Rd=Rd,
                                bore_r=bore_r, hole_r=hole_r), scale)
    # absolute sizes (explicit hole / real bearing) land after scaling
    if hole_r is not None:
        size["hole_r"] = float(hole_r)
    if bearing_seat == "output_pins":
        if r_pin is None:
            size["r_pin"] = bearing_id / 2.0
        if hole_r is None:
            size["hole_r"] = bearing_od / 2.0
    checks = check_design(size["Zc"], size["Zp"], size["R"], size["e"],
                          size["Rr"], size["t_rim"], D_max, i,
                          tolerance_pct, size["Z_out"], size["Rd"],
                          size["r_pin"])
    guidance = guidance_for(checks, language)
    if round(i) > 87:
        guidance = guidance + [{"key": "guidance_rv_suggestion",
                                "values": {"i": i}}]
    design = Design(
        kind="cycloid", i=i, D_max=D_max, profile=None, checks=checks,
        feasible=all(c.passed for c in checks), guidance=guidance,
        alternatives=None, scale=scale, bearing_seat=bearing_seat,
        bearing_id=bearing_id, bearing_od=bearing_od, **size,
        i_real=float(size["Zc"]),
        dev_pct=abs(size["Zc"] - i) / i * 100.0,
    )
    design.profile = profile_working(size["R"], size["e"], size["Zp"],
                                     size["Rr"], 720)
    if (min(math.hypot(x, y) for x, y in design.profile) <= 1e-9
            or _rollers_cover_center(size["R"], size["e"],
                                     size["Zp"], size["Rr"], 720)):
        # profile collapsed to the center or swallowed by the rollers:
        # no usable profile exists for this roller radius
        design.feasible = False
        design.guidance = design.guidance + [
            {"key": "guidance_profile", "values": {"rr": size["Rr"]}}]

    alternatives = []
    for Zc in range(best - 3, best + 4):
        if Zc < 6 or Zc > 87 or Zc == best:
            continue
        alt = _scaled(_size_stage(Zc, D_max), scale)
        alt_checks = check_design(alt["Zc"], alt["Zp"], alt["R"], alt["e"],
                                  alt["Rr"], alt["t_rim"], D_max, i,
                                  tolerance_pct, alt["Z_out"], alt["Rd"],
                                  alt["r_pin"])
        failed = next((c.key for c in alt_checks if not c.passed), None)
        alternatives.append({"Zc": Zc,
                             "dev_pct": abs(Zc - i) / i * 100.0,
                             "failed": failed})
    alternatives.sort(key=lambda a: (a["dev_pct"], abs(a["Zc"] - best),
                                     a["Zc"]))
    design.alternatives = alternatives[:max(0, int(n_alt))]
    return design


def kinematics_line(design, language="es"):
    """Plain-words roles: who drives, who is driven, what the output does."""
    if design.kind == "cycloid":
        return i18n.t("kinematics_cycloid", language, ratio=design.i_real)
    if design.kind == "rv":
        return i18n.t("kinematics_rv", language, ratio=design.i_real)
    return ""
