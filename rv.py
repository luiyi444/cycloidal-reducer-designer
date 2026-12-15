"""Two-stage RV mode: a front planetary stage driving a cycloidal disc.

The front stage (ring fixed, sun in, carrier out) multiplies the input by
i1 = 1 + Zr/Zs; the cycloidal stage multiplies by Zc. Tooth counts follow
the planetary congruences (parity, N=3 assembly, adjacency) with standard
modules; the cycloidal stage reuses the single-stage sizing and checks.
"""
from __future__ import annotations

import math

import cycloid
import i18n

MODULE_SERIES = (0.5, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)


def _largest_module(bound):
    """Largest standard module that fits the bound, or None."""
    for m in reversed(MODULE_SERIES):
        if m <= bound:
            return m
    return None


def front_stage(i1, D_max, N=3, tolerance_pct=None):
    """First valid front planetary stage for ratio i1, or None.

    Sweeps the sun tooth count upward from 17. The ring count starts at
    max(ceil(Zs*(i1-1)), Zs+34) — the ratio target or the Zpp >= 17 floor,
    whichever is larger — and walks up until parity and (Zs+Zr) mod N hold.
    With tolerance_pct, the candidate must also sit within that relative
    deviation of i1; once the walk passes above the window, larger Zr only
    worsens it. Structural failures that grow with Zr (adjacency, module
    fit) stop the walk for that sun.
    """
    for Zs in range(17, 401):
        Zr = max(math.ceil(Zs * (i1 - 1.0)), Zs + 34)
        for _ in range(12):        # parity + mod N resolve within 2*lcm steps
            if (Zr - Zs) % 2 != 0 or (Zs + Zr) % N != 0:
                Zr += 1
                continue
            Zpp = (Zr - Zs) // 2
            if (Zs + Zpp) * math.sin(math.pi / N) <= Zpp + 2.0:
                break              # larger Zr only worsens adjacency
            m = _largest_module(D_max / (Zr + 2.5))
            if m is None:
                break              # larger Zr only shrinks the module
            i1_real = 1.0 + Zr / Zs
            if tolerance_pct is not None:
                dev = abs(i1_real - i1) / i1
                if dev > tolerance_pct / 100.0:
                    if i1_real > i1:
                        break      # above the window: walking up is worse
                    Zr += 1
                    continue
            return {"Zs": Zs, "Zpp": Zpp, "Zr": Zr, "m": m, "i1": i1,
                    "i1_real": i1_real, "D_ext": m * (Zr + 2.5)}
    return None


def solve_rv(i_total, D_max, *, tolerance_pct=5.0, language="es"):
    """Solve the two-stage train: front planetary + cycloidal disc.

    Sweeps the cycloidal lobe count downward from min(87, floor(i/3)) so
    the front ratio stays small; the first split whose front stage exists
    and whose total deviation fits the tolerance wins.
    """
    if not (math.isfinite(i_total) and i_total > 0.0):
        raise ValueError("i must be a finite number greater than zero")
    if not (math.isfinite(D_max) and D_max > 0.0):
        raise ValueError("D_max must be a finite number greater than zero")

    Zc_start = min(87, max(6, int(i_total // 3)))
    Zc, front = Zc_start, None
    for Zc in range(Zc_start, 5, -1):
        front = front_stage(i_total / Zc, D_max, tolerance_pct=tolerance_pct)
        if front is not None:
            break

    size = cycloid._size_stage(Zc, D_max)
    if front is None:
        checks = cycloid.check_design(
            size["Zc"], size["Zp"], size["R"], size["e"], size["Rr"],
            size["t_rim"], D_max, i_total, tolerance_pct,
            size["Z_out"], size["Rd"], size["r_pin"])
        guidance = cycloid.guidance_for(checks, language) + [
            {"key": "guidance_rv_infeasible",
             "values": {"i": i_total, "d_max": D_max}}]
        return cycloid.Design(
            kind="rv", i=i_total, D_max=D_max, front=None, checks=checks,
            profile=cycloid.profile_working(size["R"], size["e"],
                                            size["Zp"], size["Rr"], 720),
            feasible=False, guidance=guidance, alternatives=[], **size,
            i_real=float(size["Zc"]),
            dev_pct=abs(size["Zc"] - i_total) / i_total * 100.0)

    i_real = front["i1_real"] * Zc
    dev_pct = abs(i_real - i_total) / i_total * 100.0
    stage_checks = cycloid.check_design(
        size["Zc"], size["Zp"], size["R"], size["e"], size["Rr"],
        size["t_rim"], D_max, i_total, tolerance_pct,
        size["Z_out"], size["Rd"], size["r_pin"], i_real=i_real)
    Zs, Zpp, Zr = front["Zs"], front["Zpp"], front["Zr"]
    adj_gap = ((Zs + Zpp) * math.sin(math.pi / 3) - (Zpp + 2.0))
    front_checks = [
        cycloid.CheckResult(
            "front_ratio", dev_pct <= tolerance_pct,
            {"i1": front["i1"], "i1_real": front["i1_real"],
             "dev_pct": dev_pct}),
        cycloid.CheckResult("front_adjacency", adj_gap > 0.0,
                            {"gap": adj_gap}),
        cycloid.CheckResult("front_envelope", front["D_ext"] <= D_max,
                            {"d_ext": front["D_ext"], "d_max": D_max}),
    ]
    checks = stage_checks + front_checks
    return cycloid.Design(
        kind="rv", i=i_total, D_max=D_max, front=front,
        profile=cycloid.profile_working(size["R"], size["e"],
                                        size["Zp"], size["Rr"], 720),
        checks=checks, feasible=all(c.passed for c in checks),
        guidance=cycloid.guidance_for(checks, language), alternatives=[],
        **size, i_real=i_real, dev_pct=dev_pct)
