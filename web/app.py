"""Optional Streamlit interface for the cycloidal reducer calculator.

This module intentionally breaks the project's stdlib-only rule: it needs
Streamlit and matplotlib. It exists for designers who prefer the browser
over the desktop window; the calculation core is the same stdlib-only
cycloid/rv modules, so nothing here re-implements the math. The desktop
app (python desktop.py) remains the zero-dependency path.

Install:  pip install streamlit matplotlib
Run:      streamlit run web/app.py
"""
import math
import os
import sys

import matplotlib
import matplotlib.pyplot as plt
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cycloid          # noqa: E402
import dxf              # noqa: E402
import fusion_export    # noqa: E402
import i18n             # noqa: E402
import inventor_export  # noqa: E402
import rv               # noqa: E402

st.set_page_config(page_title=i18n.t("app_title", "es"), layout="wide")

lang = st.sidebar.radio("Language / Idioma", ("es", "en"),
                        format_func=lambda l: l.upper())


def t(key, **values):
    return i18n.t(key, lang, **values)


st.title(t("app_title"))

mode = st.sidebar.radio(t("mode_cycloid") + " / " + t("mode_rv"),
                        ("cycloid", "rv"),
                        format_func=lambda m: t("mode_" + m))
i_ratio = st.sidebar.text_input(t("field_ratio"), "25")
d_max = st.sidebar.text_input(t("field_d_max"), "120")
tol = st.sidebar.text_input(t("field_tolerance"), "5")
n_alt = st.sidebar.text_input(t("field_n_alt"), "3")

st.sidebar.subheader(t("section_advanced"))
adv = {}
for key, field in (("Rr", "field_roller_r"), ("e", "field_ecc"),
                   ("t_rim", "field_rim"), ("Z_out", "field_z_out"),
                   ("Rd", "field_rd"), ("r_pin", "field_r_pin")):
    text = st.sidebar.text_input(t(field), "")
    if text.strip():
        adv[key] = text.strip()

status = st.empty()
try:
    i_val = cycloid.parse_number(i_ratio)
    d_val = cycloid.parse_number(d_max)
    tol_val = cycloid.parse_number(tol) if tol.strip() else 5.0
    n_alt_val = int(cycloid.parse_number(n_alt)) if n_alt.strip() else 3
    if mode == "rv":
        design = rv.solve_rv(i_val, d_val, tolerance_pct=tol_val,
                             language=lang)
    else:
        parsed = {k: cycloid.parse_number(v) for k, v in adv.items()}
        design = cycloid.solve_single(
            i_val, d_val, Rr=parsed.get("Rr"), e=parsed.get("e"),
            t_rim=parsed.get("t_rim"), Z_out=parsed.get("Z_out"),
            Rd=parsed.get("Rd"), r_pin=parsed.get("r_pin"),
            tolerance_pct=tol_val, n_alt=n_alt_val, language=lang)
except ValueError as exc:
    status.error(t("error_input", detail=str(exc)))
    st.stop()

status.success(t("status_ok", dev=design.dev_pct) if design.feasible
               else t("status_infeasible"))
st.caption(cycloid.kinematics_line(design, lang))

left, right = st.columns(2)

with left:
    st.subheader(t("section_checks"))
    for check in design.checks:
        icon = "PASS" if check.passed else "FAIL"
        numbers = ", ".join("{} = {:.2f}".format(k, v)
                            if isinstance(v, (int, float))
                            else "{} = {}".format(k, v)
                            for k, v in check.values.items())
        st.markdown("{} **{}** — {}".format(
            icon, t("check_" + check.key), numbers))
    for entry in design.guidance:
        st.error("→ " + t(entry["key"], **entry["values"]))

    st.subheader(t("section_alternatives"))
    if design.alternatives:
        for alt in design.alternatives:
            state = t("check_pass" if alt["failed"] is None else "check_fail")
            st.markdown(t("alt_row", zc=alt["Zc"],
                          dev="{:.2f}".format(alt["dev_pct"]), state=state))
    else:
        st.markdown(t("alt_none"))

with right:
    st.subheader(t("legend_profile"))
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    xs = [p[0] for p in design.profile]
    ys = [p[1] for p in design.profile]
    ax.plot(xs + [xs[0]], ys + [ys[0]], color="#B23A6F", lw=1.5)
    for j in range(design.Zp):
        a = 2.0 * math.pi * j / design.Zp
        ax.add_patch(plt.Circle((design.R * math.cos(a),
                                 design.R * math.sin(a)), design.Rr,
                                fill=False, color="#3A2230", lw=0.8))
    ax.add_patch(plt.Circle((0, 0), design.D_max / 2.0, fill=False,
                            color="#C9B8A8", ls="--"))
    for j in range(design.Z_out):
        a = 2.0 * math.pi * j / design.Z_out
        ax.add_patch(plt.Circle((design.Rd * math.cos(a),
                                 design.Rd * math.sin(a)), design.hole_r,
                                fill=False, color="#4A6FA5", lw=0.8))
    ax.set_aspect("equal")
    ax.set_xlabel("mm")
    ax.set_ylabel("mm")
    st.pyplot(fig)
    plt.close(fig)

st.subheader(t("section_export"))
import tempfile           # noqa: E402
with tempfile.NamedTemporaryFile(suffix=".dxf", delete=False) as fh:
    dxf.write_dxf(fh.name, design)
    fh.seek(0)
    dxf_bytes = fh.read()
os.unlink(fh.name)

col1, col2, col3 = st.columns(3)
col1.download_button(t("export_dxf"), dxf_bytes, "design.dxf", "application/dxf")
col2.download_button(
    t("export_fusion"), fusion_export.generate_fusion_script(design),
    "design_fusion.py", "text/x-python")
col3.download_button(
    t("export_inventor"), inventor_export.generate_inventor_snippet(design),
    "design_inventor.txt", "text/plain")
