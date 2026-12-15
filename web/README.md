# Web UI (optional, browser)

A Streamlit version of the calculator for designers who prefer the
browser. It reuses the same stdlib-only calculation core (`cycloid.py`,
`rv.py`, `dxf.py`, `fusion_export.py`, `inventor_export.py`) — the web
layer only adds the interface.

## Why it is optional and separate

The project's rule is **standard library only**: no pip install, no
virtual environment, no server. `web/` is the documented exception: it
needs two third-party packages (Streamlit for the interface, matplotlib
for the profile plot) and runs a local web server. Nothing in the main
path imports it.

## Install and run

    pip install streamlit matplotlib
    streamlit run web/app.py

The browser opens at http://localhost:8501. Inputs, checks, guidance,
alternatives, the profile plot and the three CAD downloads (DXF,
Fusion 360 script, Inventor snippet) mirror the desktop app, and the
EN/ES switch lives in the sidebar.
