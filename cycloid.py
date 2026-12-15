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

