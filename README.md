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
| Part diagrams | Selector under the schematic: every transmission part drawn with callouts and its live values |
| Exports | DXF R12 sketch, Fusion 360 script, Inventor iLogic snippet |

Everything recalculates as you type; the decimal comma is accepted in
every numeric field ("2,5" = 2.5). The EN/ES pill in the header switches
the window without losing what you typed.

### Part diagrams, one selector away

Under the schematic a selector offers the top view plus six annotated
diagrams: cycloid disc, fixed ring, output carrier, roller pin plate,
eccentric input shaft and the whole drive in side section. Each one
names its elements with leader-line callouts that carry the numbers of
the transmission currently on screen — the same layer names the DXF
uses (PROFILE, OUTPUT, BORE, RING, CARRIERPINS, JOURNAL…), in the same
color as the element they point at, so every figure in the parts panel
can be located on the shape. The shaft and assembly diagrams need the
input torque; without it they answer with the same guidance as the
parts panel.

## Using the exports

Every transmission part exports on its own — disc, fixed ring, output
carrier, roller pin plate, eccentric shaft — so the disc sketch never
mixes with the ring gear or its roller pins. The part selector above the
buttons chooses the piece (or *all*, which writes one file per part).
Geometry arrives as 2D sketch data in millimeters; building the solid
(extrude, addendums, keyways, tolerances) happens in your CAD tool,
starting from one of these:

**DXF (`.dxf`) — universal CAD interchange.** Open it with any CAD
(AutoCAD, Inventor, SolidWorks, FreeCAD, LibreCAD, or Fusion's
*Insert → Insert DXF*). The disc file holds the closed `PROFILE`
polyline — rebuilt at 120 points per lobe for the export, so the lobes
read as smooth curves at any zoom — plus the `BORE` central bearing bore
and `OUTPUT`, the output-pin pitch circle and holes. Nothing else: the
ring's rollers and pitch belong to the ring part file.

**Fusion 360 script (`.py`) — one-click sketch.** In Fusion 360 open the
*Utilities* tab → *Add-Ins* → *Scripts and Add-Ins*, press the green `+`
under Scripts, point it at the exported file, select it and press *Run*.
The script draws the disc as one fitted spline through high-resolution
sample points, plus the output and bearing-bore circles. The spline ships open on
purpose — Fusion fits a closed loop poorly through hundreds of points —
so close it in the sketch (a coincident constraint between the first and
last points, or a quick trim) before extruding. If you prefer zero
cleanup, insert the DXF instead.

**Inventor snippet (`.txt`) — iLogic rule.** With a part document open,
open the iLogic browser (Manage tab → *Add Rule*), paste the snippet
body and run the rule. Like a gear-tooth export, the disc arrives as
**one Zc-th sector of its outer contour**, drawn as a single fitted
spline through ~120 sample points — a spline through the whole
3000-point outline is too heavy for Inventor to extrude. Finish the
profile yourself: select the spline, sketch **Circular Pattern**, axis
through the origin, `Zc` occurrences over 360° — the copies close into
the full contour because each sector ends exactly where the next one
starts. The bore and the output-pin circles are drawn complete. The
spline goes through an `ObjectCollection` of sample points; the API name
differs across Inventor releases, so the body tries `SketchSplines.Add`
first and falls back to `SketchSplinesFitted`. The body is plain VB.NET
for iLogic; VBA users should wrap it in their own `Sub … End Sub`,
re-add VBA's object assignment (`Set`), which the snippet deliberately
omits, and replace the `Try/Catch` with `On Error GoTo` handling.

The disc profile is rebuilt for the exports at 120 points per lobe
(3120 points for the reference case — chord sagitta below 3 µm): the
DXF polyline and the Fusion/Inventor spline fit points come from that
dense curve, so the lobes are smooth in CAD, not faceted. The export
always reflects the design currently on screen.

Units: the DXF is millimeters (`$INSUNITS = 4`). The Fusion and
Inventor APIs measure internally in centimeters, so their scripts embed
the same millimeter values you see everywhere else and convert them as
they draw (`MM = 0.1`) — every sketch lands at true scale, with the
diameters the README and the coupling table state.

## Transmission parts

A cycloidal reducer is more than its disc. With an input torque given
(Advanced → *Input torque T*), the program sizes the four parts around
the disc so the set assembles into a working transmission:

| Part | What it is | Geometry the program gives you |
|------|------------|--------------------------------|
| Eccentric input shaft | Carries the motor torque into the disc | Stub Ø `d_in`, eccentric journal Ø `d_ecc` offset by `e`, bearing seat, reserved coupling stub |
| Output carrier | Takes the disc's rotation to the output shaft | Plate, `Z_out` output pins of radius `r_pin` on the pin circle `Rd`, central hub bore of radius `Rd/3` |
| Fixed ring | The hatched ring the rollers ride in | Bore radius `R + Rr`, outside radius `D_max/2`, `Zp` roller pins of radius `0.6·Rr` on the pitch circle |
| Roller pin plate | Carries the ring's rollers, bolted to the ring's face | Plate of radius `R + 0.6·Rr + t_rim`, `Zp` roller pins of radius `0.6·Rr` on the pitch circle `R`, central bore of radius `bore_r + e` |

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

- *Fixed ring* — two concentric circles (`RING`) plus the `Zp` roller-pin
  pattern (`RINGPINS`, radius `0.6·Rr` on the pitch circle).
- *Roller pin plate* — the plate that carries those roller pins
  (`PINPLATE`, with its `Zp` pins on `PINPLATEPINS`), bolted to the
  ring's face.
- *Output carrier* — plate and hub bore (`CARRIER`) plus the `Z_out`
  output pins (`CARRIERPINS`).
- *Eccentric input shaft* — front view (`BEARING` bore envelope,
  `JOURNAL` eccentric circle, `SHAFT` stub circle) and, in the DXF, a
  side view to the right of the front one with the journal and coupling
  stub lengths as rectangles. Requires a positive input torque, an
  eccentric stage, and every coupling check passing — otherwise the
  export refuses rather than write a shaft that cannot be assembled.
- *All parts* — writes five files next to the chosen path, suffixed
  `_disc`, `_ring`, `_carrier`, `_pinplate` and `_shaft`. The shaft obeys
  the same refusal rule, so the kit exports only when it assembles.

Every per-part file carries the coupling table as comments (DXF code
999, `#` in Fusion, `'` in Inventor), so the dimensions survive even if
you never open the app again. The disc export is unchanged by the
selector: set it back to *Cycloid disc* for exactly the historical
single-file output.

## What to extrude, part by part

The exports are 2D sketches in millimeters (Y up). They fix the in-plane
geometry; thicknesses and widths are your call unless the coupling table
states them. The rule that avoids most confusion: **a closed polyline or
an outer circle is material to extrude; circles in a `*PINS` group or
`BEARING` are features to cut or references to check against.** Each
part file carries only its own geometry — the disc has no ring
construction in it. The one genuinely counter-intuitive part is the
eccentric shaft. All numbers below are the reference case (i = 25,
D_max = 120, T = 10 N·m, every check passing).

### Cycloid disc

![Cycloid disc export: PROFILE (blue closed polyline), OUTPUT holes (green, 12× Ø14.81 at Rd=29.51), BORE (red, Ø14.42). Dashed circles: ENVELOPE Ø120, PITCH R=50, OUTPUT pitch reference (green dashed). Inventor: one 25-th sector spline, circular-pattern 25× about origin](docs/figures/disc.png)

1. Extrude the `PROFILE` polyline — the closed disc outline — to your
   disc thickness. From the Inventor snippet: the sketch holds one
   `Zc`-th sector as a spline — circular-pattern it `Zc` times about
   the origin (360° total) and the copies close into the full contour,
   exactly like patterning one gear tooth.
2. Cut the `Z_out` output holes through: the `OUTPUT` circles of radius
   `r_pin + e` (7.40 mm, at pitch radius `Rd` = 29.51 mm, 12 of them).
   The extra `e` in the radius is the eccentricity clearance that lets
   the carrier pins roll inside them. The bare `OUTPUT` circle at the
   center (radius `Rd`) is only the hole pattern's pitch — reference,
   do not cut it.
3. Cut the central hole for the eccentric bearing: the `BORE` circle,
   Ø `2·bore_r` = 14.42 mm, through. The bearing seat scales with the
   eccentricity (`bore_r` = 3·e by default) and never with the output
   pins: changing `r_pin` or `Z_out` only moves and resizes the `OUTPUT`
   holes, nothing else on the disc.
4. The disc file contains nothing else — the pitch circle and the
   `Zp` rollers belong to the fixed ring, and they live in the ring
   part export.

### Eccentric input shaft

This part is **two cylinders on parallel axes `e` apart — never revolve
it**. The offset between the stub axis and the journal axis *is* the
eccentricity that makes the disc orbit; centering the journal would stop
the machine from working.

![Front view of the eccentric input shaft export: the JOURNAL circle (orange, eccentric lobe), the SHAFT circle (plum, input stub) and the dashed BEARING reference circle (disc bore), with the e = 2.40 mm offset between the two centers](docs/figures/shaft-front.png)

![Side section of the assembled eccentric input shaft: the cycloid disc, the hatched eccentric bearing in its bore, the JOURNAL lobe inside it and the SHAFT stub continuing outward on a parallel axis e = 2.40 mm below](docs/figures/shaft-side.png)

The figures use the reference-case numbers. Reading them: **JOURNAL**
(orange) is the lobe that enters the disc — it turns about its own axis,
offset `e` from the input axis. **SHAFT** (plum) is the input stub you
couple the motor to. **BEARING** (hatched) is the eccentric bearing — a
ring, ID `d_ecc`, OD `2·bore_r` — that joins lobe and disc bore; in the
front view it appears only as the dashed reference circle you check the
bearing's outside diameter against.

1. Extrude the `JOURNAL` circle (Ø `d_ecc` = 11.42 mm, centered at
   (`e`, 0) = (2.40, 0)) by `l_ecc` = 11.42 mm. This is the lobe that
   enters the disc's bearing seat.
2. Extrude the `SHAFT` circle (Ø `d_in` = 10.84 mm, centered at (0, 0))
   by `l_couple` = 16.26 mm, starting at the journal's far face. This is
   the stub you couple to the motor — keyway, clamping set or flange is
   your design.
3. Join both extrusions into one body. Axial order: journal first (into
   the disc), stub outward.
4. The `BEARING` circle (Ø `2·bore_r` = 14.42 mm at (0, 0)) is a
   reference — the disc bore the eccentric bearing sits in. Check your
   bearing's outside diameter against it; never extrude it.

The DXF adds a side view to the right of the front one, with the journal
and stub lengths drawn as rectangles. The Fusion and Inventor exports
are front view only — take the two lengths from the coupling-table
comments inside the file.

### Output carrier

![Output carrier export: CARRIER outer plate (blue, Ø81.02), CARRIERPINS (green, 12 pins Ø10.00 at Rd=29.51 — EXTRUDE as protruding pins), hub bore (red, Ø19.67 cut through). Dashed circle: pin pitch reference](docs/figures/carrier.png)

1. Extrude the outer `CARRIER` circle (Ø `2·plate_r` = 81.02 mm) to your
   plate thickness.
2. Extrude the `CARRIERPINS` circles (radius `r_pin` = 5.00 mm at radius
   `Rd` = 29.51 mm, 12 of them) as **pins protruding from one face —
   they are pins, not holes**. Their length is your call: long enough to
   cross the disc's output holes plus whatever spacers or roller
   bearings you fit on them.
3. Cut the small `CARRIER` circle (radius `Rd/3` = 9.84 mm) through as
   the hub bore for your output shaft.

### Fixed ring

![Fixed ring export: RING annulus (blue, bore Ø108.00 / outside Ø120.00), RINGPINS (orange, 26 pins Ø4.80 at R=50.00 — PIN PATTERN only, NOT holes), ROLLERS (red, 26 rollers Ø8.00 at R=50.00 — the actual rolling elements). Dashed circle: pin pitch reference. Gray dashed: disc sweep max Ø96.79 inside bore](docs/figures/ring.png)

1. Extrude the annulus between the two `RING` circles — bore Ø
   `2·(R + Rr)` = 108.00 mm, outside Ø `D_max` = 120.00 mm — to the ring
   width (your call). This bore is the roller chamber: the disc profile
   stays well inside it even while orbiting (largest disc diameter
   96.79 mm here, plus the `e` orbit — under 102 mm against the
   108.00 mm bore).
2. The `RINGPINS` circles (radius `0.6·Rr` = 2.40 mm at radius
   `R` = 50 mm, `Zp` = 26 of them) are the **roller-pin pattern**, not
   features to cut in the annulus.
3. The `ROLLERS` circles (radius `Rr` = 4.00 mm at radius `R` = 50 mm,
   `Zp` = 26 of them) are the **actual rollers** — the rolling elements
   that contact the disc profile. Use these to verify roller-to-disc
   clearance and backlash in CAD. At the roller plane the ring has no
   material inside its bore — the disc lobes sweep through there — so
   the rollers ride on pins carried by the roller pin plate (next
   section), bolted to the ring's face.

The coupling table in the export includes:
- Roller: Ø `2·Rr` = 8.00 mm (R `Rr` = 4.00 mm) at pitch `R` = 50.00 mm
- Roller pin: Ø `2·0.6·Rr` = 4.80 mm at pitch `R` = 50.00 mm

### Roller pin plate

![Roller pin plate export: PINPLATE outer plate (blue, Ø116.80), PINPLATEPINS (orange, 26 pins Ø4.80 at R=50.00 — EXTRUDE as pins toward ring), central bore (red, Ø19.23 cut through — clears eccentric shaft orbit). Dashed circle: pin pitch reference](docs/figures/pinplate.png)

The fixed ring cannot hold its own rollers: at the roller plane every
millimeter inside the bore belongs to the disc's sweep. The pins
therefore stand on their own plate, bolted to the ring's face — the same
pin-plate construction as the output carrier, on the ring's side.

1. Extrude the outer `PINPLATE` circle (Ø `2·(R + 0.6·Rr + t_rim)` =
   116.80 mm) to your plate thickness.
2. Extrude the `PINPLATEPINS` circles (radius `0.6·Rr` = 2.40 mm at
   radius `R` = 50 mm, 26 of them) as **pins protruding from the face
   that meets the ring** — long enough to reach the roller plane and
   carry the roller sleeves across the disc thickness.
3. Cut the small `PINPLATE` circle (radius `bore_r + e` = 9.62 mm,
   Ø 19.23 mm) through as the central bore. Its radius is the disc bore
   envelope swept by the orbit (`bore_r + e`), so it clears the spinning
   input shaft and its eccentric journal.

Fit roller sleeves of Ø `2·Rr` = 8.00 mm over the pins: the sleeve
outside diameter is the rolling surface the disc profile was generated
against, and the pin (Ø `1.2·Rr` = 4.80 mm) is the sleeve's spindle.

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
| `docs/figures/` | TikZ sources and PNGs for all part diagrams: `disc.tex` (cycloid disc), `shaft-front.tex` / `shaft-side.tex` (eccentric shaft), `carrier.tex` (output carrier), `ring.tex` (fixed ring), `pinplate.tex` (roller pin plate) — rebuild with `pdflatex *.tex && pdftoppm -png -r 300 -singlefile *.pdf *` |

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
