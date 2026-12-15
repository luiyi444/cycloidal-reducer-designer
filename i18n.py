"""Every user-facing sentence, in English and Spanish.

Shared by the calculation core and the interface so nothing is translated
twice or left behind. t(key, language, **values) falls back to the English
reference wording for unsupported language codes. Spanish is the default.
"""

STRINGS = {
    "en": {
        "app_title": "Cycloidal Reducer Calculator",
        "mode_cycloid": "Single-stage cycloidal",
        "mode_rv": "Two-stage RV",
        "field_ratio": "Requested Ratio i",
        "field_d_max": "Maximum outside diameter D_max (mm)",
        "field_roller_r": "Roller radius Rr (mm)",
        "field_ecc": "Eccentricity e (mm)",
        "field_rim": "Ring rim t_rim (mm)",
        "field_z_out": "Output pins Z_out",
        "field_rd": "Output pin circle radius Rd (mm)",
        "field_r_pin": "Output pin radius r_pin (mm)",
        "field_tolerance": "Ratio tolerance (%)",
        "field_n_alt": "Alternatives to list",
        "section_params": "Parameters",
        "section_results": "Results",
        "section_checks": "Design checks",
        "section_alternatives": "Alternatives",
        "section_export": "Export to CAD",
        "section_advanced": "Advanced",
        "error_input": "Invalid input: {detail}",
        "legend_driver": "Driver",
        "legend_driven": "Driven",
        "legend_fixed": "Fixed",
        "legend_envelope": "Allowed envelope",
        "guidance_undercut": "Reduce Rr below the minimum tip curvature "
                             "radius, about {rho:.2f} mm (now Rr = {rr:.2f} mm).",
        "guidance_envelope": "The outside diameter {d_ext:.1f} mm exceeds the "
                             "{d_max:.1f} mm envelope: reduce R (and Rr) or allow "
                             "a larger D_max.",
        "guidance_overlap": "Rollers touch: the free gap is {gap:.2f} mm. "
                            "Reduce Rr or allow a larger D_max for a bigger R.",
        "guidance_ratio": "The real ratio deviates {dev_pct:.2f}% "
                          "(i_real = {i_real:.4f}), above the {tolerance_pct:.2f}% "
                          "tolerance: adjust i or relax the tolerance.",
        "guidance_cusp": "e*Zp = {ezp:.2f} does not exceed R = {R:.2f}: the "
                         "trochoid closes into cusps. Increase e or lower Zc.",
        "guidance_output_fit": "The output pin ring does not fit inside the "
                               "disc: reduce Z_out, r_pin or Rd.",
        "guidance_output_clear": "Output pins collide with each other: "
                                 "reduce Z_out or r_pin.",
        "guidance_rv_suggestion": "One stage cannot reach i = {i:.0f}: a "
                                  "single disc tops out at Zc = 87. Use the "
                                  "two-stage RV mode (planetary stage in front).",
        "kinematics_cycloid": "Eccentric drives, disc driven, ring fixed - "
                              "the output turns {ratio:.1f}x slower and "
                              "opposite to the input.",
        "kinematics_rv": "Front planetary stage x cycloidal disc - total "
                         "reduction {ratio:.1f}x, output opposite to the input.",
        "check_front_ratio": "Front stage ratio i1",
        "check_front_adjacency": "Front planet adjacency",
        "check_front_envelope": "Front stage envelope",
        "guidance_rv_infeasible": "No two-stage RV combination reaches "
                                  "i = {i:.0f} inside D_max = {d_max:.1f} mm: "
                                  "increase D_max or relax the tolerance.",
        "guidance_profile": "The roller radius {rr:.2f} mm yields no usable "
                            "profile: increase Rr (or check e and R).",
        "check_ratio": "Ratio i_real vs requested i",
        "check_cusp": "Cusp floor (e*Zp > R)",
        "check_undercut": "Roller fits flank curvature (Rr < rho)",
        "check_roller_overlap": "Rollers do not touch",
        "check_envelope": "Outside diameter within D_max",
        "check_output_fit": "Output pins fit inside the disc",
        "check_output_clear": "Output pins do not collide",
        "check_pass": "PASS",
        "check_fail": "FAIL",
        "export_dxf": "Export DXF",
        "export_fusion": "Fusion 360 script",
        "export_inventor": "Inventor snippet",
        "status_ok": "Feasible design - deviation {dev:.2f}%",
        "status_infeasible": "Infeasible: read the checks and the guidance",
        "alt_row": "Zc = {zc} - deviation {dev} % - {state}",
        "alt_none": "No alternatives in range",
        "section_schematic": "Schematic",
        "rv_guide_title": "How the RV mode works",
        "rv_guide_body": "Two cascaded stages: a front planetary train "
                         "(ring fixed, sun in, carrier out) with "
                         "i1 = 1 + Zr/Zs, driving the cycloidal disc, "
                         "which multiplies by Zc. Total: i = i1 * Zc.\n"
                         "You enter the total i and D_max - the advanced "
                         "fields of the single mode do not apply here.\n"
                         "The solver sweeps Zc downward for the split that "
                         "fits the envelope and the tolerance, then solves "
                         "the front stage with standard modules.\n"
                         "Use it for i above ~30: a single stage tops out "
                         "at Zc = 87. No solution? Raise D_max or relax "
                         "the tolerance.",
        "front_table_title": "Front planetary stage",
        "front_table_row": "Zs = {zs}   Zpp = {zpp}   Zr = {zr}   "
                           "m = {m} mm   i1 = {i1}   D_ext = {dext} mm",
        "legend_rollers": "Rollers on the fixed ring",
        "legend_profile": "Disc working profile",
        "legend_output": "Output pin ring",
    },
    "es": {
        "app_title": "Calculadora de Reductores Cycloidales",
        "mode_cycloid": "Cycloidal de 1 etapa",
        "mode_rv": "RV de 2 etapas",
        "field_ratio": "Relación pedida i",
        "field_d_max": "Diámetro exterior máximo D_max (mm)",
        "field_roller_r": "Radio de rodillo Rr (mm)",
        "field_ecc": "Excentricidad e (mm)",
        "field_rim": "Pared del anillo t_rim (mm)",
        "field_z_out": "Pines de salida Z_out",
        "field_rd": "Radio del círculo de pines Rd (mm)",
        "field_r_pin": "Radio del pin de salida r_pin (mm)",
        "field_tolerance": "Tolerancia de relación (%)",
        "field_n_alt": "Alternativas a mostrar",
        "section_params": "Parámetros",
        "section_results": "Resultados",
        "section_checks": "Condiciones de diseño",
        "section_alternatives": "Alternativas",
        "section_export": "Exportar a CAD",
        "section_advanced": "Avanzado",
        "error_input": "Datos de entrada no válidos: {detail}",
        "legend_driver": "Motriz",
        "legend_driven": "Conducido",
        "legend_fixed": "Fijo",
        "legend_envelope": "Envolvente permitida",
        "guidance_undercut": "Reduce Rr por debajo del radio de curvatura "
                             "mínimo en las puntas, unos {rho:.2f} mm "
                             "(ahora Rr = {rr:.2f} mm).",
        "guidance_envelope": "El diámetro exterior {d_ext:.1f} mm supera la "
                             "envolvente de {d_max:.1f} mm: reduce R (y Rr) o "
                             "permite un D_max mayor.",
        "guidance_overlap": "Los rodillos se tocan: la holgura libre es de "
                            "{gap:.2f} mm. Reduce Rr o permite un D_max mayor "
                            "para un R mayor.",
        "guidance_ratio": "La relación real se desvía un {dev_pct:.2f} % "
                          "(i_real = {i_real:.4f}), por encima de la tolerancia "
                          "del {tolerance_pct:.2f} %: ajusta i o relaja la "
                          "tolerancia.",
        "guidance_cusp": "e*Zp = {ezp:.2f} no supera R = {R:.2f}: la trocoide "
                         "se cierra en puntas. Aumenta e o baja Zc.",
        "guidance_output_fit": "La corona de pines de salida no cabe dentro "
                               "del disco: reduce Z_out, r_pin o Rd.",
        "guidance_output_clear": "Los pines de salida chocan entre sí: "
                                 "reduce Z_out o r_pin.",
        "guidance_rv_suggestion": "Una etapa no alcanza i = {i:.0f}: un solo "
                                  "disco llega como máximo a Zc = 87. Usa el "
                                  "modo RV de 2 etapas (etapa planetaria delante).",
        "kinematics_cycloid": "Excéntrica motriz · disco conducido · anillo "
                              "fijo — la salida gira {ratio:.1f}× más lenta y "
                              "en sentido contrario.",
        "kinematics_rv": "Etapa planetaria delantera × cicloidal — reducción "
                         "total {ratio:.1f}×, salida en sentido contrario a "
                         "la entrada.",
        "check_front_ratio": "Relación de la etapa delantera i1",
        "check_front_adjacency": "Adyacencia de planetarios delanteros",
        "check_front_envelope": "Envolvente de la etapa delantera",
        "guidance_rv_infeasible": "Ninguna combinación RV de dos etapas "
                                  "alcanza i = {i:.0f} dentro de "
                                  "D_max = {d_max:.1f} mm: aumenta D_max o "
                                  "relaja la tolerancia.",
        "guidance_profile": "El radio de rodillo {rr:.2f} mm no produce un "
                            "perfil utilizable: aumenta Rr (o revisa e y R).",
        "check_ratio": "Relación i_real frente a i pedida",
        "check_cusp": "Suelo anti-puntas (e*Zp > R)",
        "check_undercut": "El rodillo cabe en la curvatura del flanco (Rr < rho)",
        "check_roller_overlap": "Los rodillos no se tocan",
        "check_envelope": "Diámetro exterior dentro de D_max",
        "check_output_fit": "Los pines de salida caben en el disco",
        "check_output_clear": "Los pines de salida no chocan",
        "check_pass": "CUMPLE",
        "check_fail": "FALLA",
        "export_dxf": "Exportar DXF",
        "export_fusion": "Script de Fusion 360",
        "export_inventor": "Snippet de Inventor",
        "status_ok": "Diseño factible - desviación {dev:.2f} %",
        "status_infeasible": "Inviable: lee los checks y la guía",
        "alt_row": "Zc = {zc} - desviación {dev} % - {state}",
        "alt_none": "Sin alternativas en el rango",
        "section_schematic": "Esquema",
        "rv_guide_title": "Cómo funciona el modo RV",
        "rv_guide_body": "Dos etapas en cascada: un tren planetario frontal "
                         "(anillo fijo, sol entra, portasale) con "
                         "i1 = 1 + Zr/Zs que arrastra el disco cicloidal, "
                         "el cual multiplica por Zc. Total: i = i1 * Zc.\n"
                         "Entras i total y D_max - los avanzados del modo "
                         "simple no aplican aquí.\n"
                         "El solver barre Zc hacia abajo buscando el reparto "
                         "que cumple envolvente y tolerancia, y resuelve la "
                         "etapa frontal con módulos estándar.\n"
                         "Úsalo para i mayores de ~30: una etapa sola topa "
                         "con Zc = 87. ¿Sin solución? Sube D_max o relaja "
                         "la tolerancia.",
        "front_table_title": "Etapa planetaria frontal",
        "front_table_row": "Zs = {zs}   Zpp = {zpp}   Zr = {zr}   "
                           "m = {m} mm   i1 = {i1}   D_ext = {dext} mm",
        "legend_rollers": "Rodillos sobre el anillo fijo",
        "legend_profile": "Perfil de trabajo del disco",
        "legend_output": "Corona de pines de salida",
    },
}

DEFAULT = "es"


def t(key, language=DEFAULT, **values):
    """Translate key; unsupported codes fall back to English, then to key."""
    table = STRINGS.get(language, STRINGS["en"])
    template = table.get(key) or STRINGS["en"].get(key, key)
    return template.format(**values) if values else template


def available_languages():
    return tuple(STRINGS)
