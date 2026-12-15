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

## Status

Repository founded; implementation is planned task by task in the working
plan (local, untracked by owner choice) and tracked in a local work log.
The same `.gitignore` rule keeps `AGENTS.md`, the plan directory, the work
log and the copyrighted reference PDFs in `docs/references/` out of the
published repository.

## Layout

| File | Role |
|------|------|
| `cycloid.py` | Core: cycloidal profile, kinematics, design checks, single-stage solver |
| `rv.py` | RV two-stage mode: planetary front stage coupled to the cycloidal stage |
| `dxf.py` | DXF R12 ASCII writer (sketch import for Fusion 360 and Inventor) |
| `fusion_export.py` | Generates a Fusion 360 API script that draws the sketch |
| `inventor_export.py` | Generates an Inventor iLogic/VBA snippet |
| `i18n.py` | Every user-facing sentence, in English and Spanish |
| `desktop.py` | Tkinter window — the application |
| `web/` | Optional browser UI (needs third-party packages; documented exception) |

Run (once implemented): double-click `run.bat`, or `python desktop.py`.

Tests: `python -m unittest discover -s tests -v` — standard library only.

## Out of scope (documented, not implemented)

Tooth strength and durability (AGMA/ISO), materials and heat treatment,
face widths and tolerances, manufacturing drawings, multi-stage trains
beyond the RV front stage, inverted kinematics (fixed disc).

## References

Local PDFs in `docs/references/` (untracked): a SOLIDWORKS cycloidal drive
build guide and Benjamin Limberg's "Designing a Cycloidal Drive".
Literature: Litvin & Fuentes, *Gear Geometry and Applied Theory*;
Sensinger & Lipsey, "Cycloid vs. harmonic drives" (ICORR 2009).
