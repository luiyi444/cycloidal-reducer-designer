# Cycloidal Drive Design

Desktop calculator for single-stage cycloidal (eccentric) speed reducers,
with an RV mode that adds a planetary front stage. You enter the design
parameters; the program returns the complete cycloidal disc geometry with
the verdict of every design condition, individually explained, and hands
the profile to your CAD three ways: a DXF sketch import, a Fusion 360 API
script, and an Inventor iLogic snippet.

Python and its standard library only: no pip install, no browser, no
internet connection. Tkinter window, English/Spanish interface, Spanish
by default.

## Run

Double-click `run.bat`. That is the whole installation procedure. It
checks that Python 3.9+ and Tkinter are present and tells you exactly
what is missing if either is absent. From a terminal:

    python desktop.py

Requirements (both already included in the standard installer from
https://www.python.org/downloads/): Python 3.9 or newer, and the
"tcl/tk and IDLE" component selected by default. `run.ps1` is the same
check for a PowerShell session.

## Inputs and outputs

| Input | Meaning |
|-------|---------|
| i | Requested reduction ratio (output turns i times slower) |
| D_max (mm) | Maximum allowed outside diameter |
| Rr, e, t_rim, Z_out, Rd, r_pin | Optional manual overrides; empty = auto-sized |
| Tolerance (%) | Allowed deviation of the real ratio from i (5% default) |
| Alternatives | How many nearby tooth counts to list (3 default) |
| Mode | Single-stage cycloidal, or two-stage RV (planetary front + cycloidal) |

| Output | Meaning |
|--------|---------|
| Zc, Zp | Disc lobe count and roller count (Zp = Zc + 1) |
| R, e, Rr, t_rim | Pitch radius, eccentricity, roller radius, ring rim |
| i_real, deviation | Achieved ratio (exactly Zc, or i1·Zc in RV) and its deviation |
| Kinematics line | Who drives, who is driven, what the output does |
| Checks | PASS/FAIL per condition with the numbers behind each verdict |
| Guidance | One concrete change per failed condition |
| Alternatives | Nearby lobe counts, closest ratio first, with what each one fails |
| Schematic | Disc profile, rollers on the hatched fixed ring, pitch, output pins |
| Exports | DXF R12 sketch, Fusion 360 script, Inventor iLogic snippet |

Everything recalculates as you type; the decimal comma is accepted in
every numeric field ("2,5" = 2.5). The EN/ES pill in the header switches
the window without losing what you typed.

## Using the exports

The three buttons write the disc geometry you see on the schematic —
profile, pitch, envelope, output pins — as 2D sketch data in
millimeters. Building the solid (extrude, addendums, keyways, tolerances)
happens in your CAD tool, starting from one of these:

**DXF (`.dxf`) — universal CAD interchange.** Open it with any CAD
(AutoCAD, Inventor, SolidWorks, FreeCAD, LibreCAD, or Fusion's
*Insert → Insert DXF*). Each group sits on its own layer, so you can
switch them off independently: `PROFILE` is the closed disc outline as a
polyline, `PITCH` the disc pitch circle, `PINS` the rollers riding the
fixed ring, `ENVELOPE` the allowed outside diameter, `OUTPUT` the output
pin ring and hub hole. To model the disc, extrude the closed `PROFILE`
polyline to the disc thickness.

**Fusion 360 script (`.py`) — one-click sketch.** In Fusion 360 open the
*Utilities* tab → *Add-Ins* → *Scripts and Add-Ins*, press the green `+`
under Scripts, point it at the exported file, select it and press *Run*.
The script draws the profile as a fitted spline plus the pitch, envelope
and output circles as construction geometry, the fixed-ring rollers and
the output pin holes, in the active design. The spline ships open on
purpose — Fusion fits a closed loop poorly through hundreds of points —
so close it in the sketch (a coincident constraint between the first and
last points, or a quick trim) before extruding. If you prefer zero
cleanup, insert the DXF instead.

**Inventor snippet (`.txt`) — iLogic rule.** With a part document open,
open the iLogic browser (Manage tab → *Add Rule*), paste the snippet
body and run the rule. It draws the closed profile polygon, the pitch,
envelope and output circles, the fixed-ring rollers and the output pin
holes on the third origin work plane (XY) of the active document. The
body is plain VB.NET for iLogic; VBA users should wrap it in their own
`Sub … End Sub` and re-add VBA's object assignment (`Set`), which the
snippet deliberately omits.

All three subsample the profile to at most 400 points — visually
identical to the 720-point preview, light enough to keep CAD sketches
fast. The export always reflects the design currently on screen.

## Transmission parts

A cycloidal reducer is more than its disc. With an input torque given
(Advanced → *Input torque T*), the program sizes the three parts around
the disc so the set assembles into a working transmission:

| Part | What it is | Geometry the program gives you |
|------|------------|--------------------------------|
| Eccentric input shaft | Carries the motor torque into the disc | Stub Ø `d_in`, eccentric journal Ø `d_ecc` offset by `e`, bearing seat, reserved coupling stub |
| Output carrier | Takes the disc's rotation to the output shaft | Plate, `Z_out` pin holes of `r_pin` on the pin circle `Rd`, central hub bore `Rd/3` |
| Fixed ring | The hatched ring the rollers ride in | Bore `R + Rr`, outside `D_max/2`, `Zp` roller pockets of `0.6·Rr` on the pitch circle |

The shaft is sized as a solid shaft in pure torsion at the eccentric
stage: `T_ecc = T_in` for a single stage, `T_ecc = T_in · i1_real` when a
front planetary stage multiplies the torque first. The diameter follows
`d_in = (16·T_ecc / (π·τ))^(1/3)` with an allowable shear stress of
τ = 40 MPa — conservative on purpose, since the eccentric journal also
carries bending from the cycloid contact forces. The journal grows to
`d_in` when the torque demands it, and three checks then police the
result: the bearing plus journal must still fit the disc bore
(`bore_fit`), the journal must cover the input-shaft minimum
(`journal_covers`), and its shear must stay under τ (`journal_torsion`).
A failed check comes with guidance naming the concrete way out (lower
the torque, enlarge the design).

**The coupling is deliberately left to you.** The shaft ends in a plain
cylindrical stub — Ø `d_in`, reserved length `l_couple` (default
`1.5·d_in`, minimum 10 mm, adjustable with *Coupling reserve*) — and the
program stops there: whether you couple the motor with a keyway, a
clamping set or a flange is your design decision. What the program gives
you is the space and every matching dimension, in the *Coupling table*
of the Parts section: disc bore (Ø and radius), eccentric bearing
(ID/OD/width), eccentric journal (Ø and offset) and the input stub
(Ø and reserved length).

**One part per export.** The part selector above the export buttons
(defaults to *Cycloid disc*) chooses what the three buttons write:

- *Fixed ring* — two concentric circles (`RING`) plus the `Zp` roller
  pockets (`RINGPINS`, Ø `0.6·Rr` on the pitch circle).
- *Output carrier* — plate and hub bore (`CARRIER`) plus the `Z_out` pin
  holes (`CARRIERPINS`).
- *Eccentric input shaft* — front view (`BEARING` bore envelope,
  `JOURNAL` eccentric circle, `SHAFT` stub circle) and, in the DXF, a
  side view to the right of the front one with the journal and coupling
  stub lengths as rectangles. Requires a positive input torque, an
  eccentric stage, and every coupling check passing — otherwise the
  export refuses rather than write a shaft that cannot be assembled.
- *All parts* — writes four files next to the chosen path, suffixed
  `_disc`, `_ring`, `_carrier` and `_shaft`. The shaft obeys the same
  refusal rule, so the kit exports only when it assembles.

Every per-part file carries the coupling table as comments (DXF code
999, `#` in Fusion, `'` in Inventor), so the dimensions survive even if
you never open the app again. The disc export is unchanged by the
selector: set it back to *Cycloid disc* for exactly the historical
single-file output.

## Reference case

i = 25, D_max = 120 → Zc = 25, Zp = 26, R = 50.0 mm, Rr = 4.0 mm,
e = 2.404 mm, t_rim = 6.0 mm, D_ext = 120.0 mm, i_real = 25.0,
deviation 0%, every check PASS, 720-point profile. Tested end to end
(`tests/test_cycloid.py`).

## Why a cycloidal scales down where an involute cannot

An involute planetary needs sun and planets at ~17 teeth minimum to avoid
undercut, which fixes a minimum size at any given module: small envelopes
force small modules and thin, fragile teeth. A cycloidal disc has no such
floor: the profile is the envelope of rollers riding an epitrochoid, so
the lobe count Zc is free to go as low as 6 (this program's floor) — few
lobes make fat, strong lobes, not undercut. And the lobe count does not
set a module: the whole geometry scales from D_max through the auto-sizing
rules, so a 40 mm envelope still produces a valid, checkable design.

## How the geometry is built

- Theoretical profile: the pin-center locus in the disc frame,
  x = R·cos τ − e·cos(Zp·τ), y = R·sin τ − e·sin(Zp·τ).
- Working profile: the inner boundary of the region swept by rollers of
  radius Rr centered on that locus — computed by ray marching from the
  disc center. Flanks come out as the normal offset of the trochoid;
  valley floors as roller-radius pockets, exactly as on a manufactured
  disc. Radii span [R − e − Rr, R + e − Rr].
- Geometric floor: e·Zp > R (with e·Zp ≤ R the trochoid closes into
  cusps). Undercut gate: Rr < ρ_tip = R·(1+k)²/(1 + Zp·k), k = e·Zp/R.
- Roller clearance: adjacent rollers never touch: Rr < R·sin(π/Zp).
- Envelope: D_ext = 2·(R + Rr + t_rim) ≤ D_max.
- Output pins: the pin ring fits inside the disc (wave motion clearance
  r_pin + e) and adjacent pins do not collide.
- RV front stage: planetary with ring fixed, sun in, carrier out:
  i1 = 1 + Zr/Zs, Zpp = (Zr − Zs)/2, parity + assembly (mod 3) +
  adjacency, standard modules only; total ratio i1_real·Zc.

## Tests

    python -m unittest discover -s tests -v

Standard library only, so this also needs nothing installed:
`test_cycloid.py` (profile geometry, curvature gate, checks, solver),
`test_rv.py` (front-stage congruences and the two reference splits),
`test_dxf.py` (round trip), `test_fusion_export.py` / 
`test_inventor_export.py` (generated code), `test_desktop.py` (the real
Tk widgets, driven with a withdrawn window), `test_i18n.py` (translation
parity and placeholders).

## Layout

| File | Role |
|------|------|
| `cycloid.py` | Core: profile, kinematics, checks, single-stage solver |
| `rv.py` | RV two-stage mode: planetary front stage + cycloidal stage |
| `dxf.py` | DXF R12 ASCII writer (sketch import for any CAD) |
| `fusion_export.py` | Fusion 360 API script generator |
| `inventor_export.py` | Inventor iLogic/VBA snippet generator |
| `i18n.py` | Every user-facing sentence, in English and Spanish |
| `desktop.py` | Tkinter window — the application |
| `run.bat` / `run.ps1` | Launchers (check Python and Tkinter first) |
| `web/` | Optional browser UI (needs third-party packages; documented exception) |

## Out of scope (documented, not implemented)

Tooth strength and durability (AGMA/ISO), materials and heat treatment,
face widths and tolerances, manufacturing drawings, multi-stage trains
beyond the RV front stage, inverted kinematics (fixed disc), web UI
feature parity.

## References

Local PDFs in `docs/references/` (untracked): a SOLIDWORKS cycloidal drive
build guide and Benjamin Limberg's "Designing a Cycloidal Drive".
Literature: Litvin & Fuentes, *Gear Geometry and Applied Theory*;
Sensinger & Lipsey, "Cycloid vs. harmonic drives" (ICORR 2009).
