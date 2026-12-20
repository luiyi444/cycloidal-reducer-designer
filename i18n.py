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
        "field_scale": "Scale factor (0.5 = half size)",
        "ring_diameter_line": "Allowed envelope: Ø{env_d:.1f} mm "
                              "(ring; Ø{bore_d:.1f} mm bore)",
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
        "section_parts": "Transmission parts",
        "part_disc": "Cycloid disc",
        "part_disc_1": "Cycloid disc 1",
        "part_disc_2": "Cycloid disc 2 (rotated)",
        "part_ring": "Fixed ring",
        "part_carrier": "Output carrier",
        "part_pinplate": "Roller pin plate",
        "part_shaft": "Eccentric input shaft",
        "part_all": "All parts",
        "parts_no_torque": "Enter the input torque (Advanced) to size "
                           "the eccentric shaft; carrier and ring do not "
                           "depend on it.",
        "parts_shaft_line": "Eccentric shaft: shaft {d_in:.2f} mm, "
                            "journal {d_ecc:.2f} mm, offset {e:.2f} mm, "
                            "length {t:.1f} mm",
        "parts_shaft_dual_line": "Dual eccentric shaft: stub {d_in:.2f} mm, "
                                 "2x journal {d_ecc:.2f} mm at +/-{e:.2f} mm "
                                 "(180 deg), length {t:.1f} mm",
        "parts_carrier_line": "Output carrier: plate {plate_r:.2f} mm, "
                              "{z} pins of {pin_r:.2f} mm at {pcd:.2f} mm",
        "parts_ring_line": "Fixed ring: bore {inner_r:.2f} mm, outside "
                           "{outer_r:.2f} mm, {z} rollers of {pin_r:.2f} mm",
        "parts_pinplate_line": "Roller pin plate: plate {plate_r:.2f} mm, "
                               "bore {bore_r:.2f} mm, {z} pins of "
                               "{pin_r:.2f} mm at {pcd:.2f} mm",
        "parts_coupling_title": "Coupling table (user-designed coupling)",
        "coupling_bore": "Disc bore: {d:.2f} mm dia (R {r:.2f})",
        "coupling_bearing": "Eccentric bearing: ID {idd:.2f} mm, "
                            "OD {od:.2f} mm, width {w:.2f} mm",
        "coupling_journal": "Eccentric journal: {d:.2f} mm dia, "
                            "offset {e:.2f} mm",
        "coupling_journal_dual": "Dual eccentric journals (180 deg): "
                                 "{d:.2f} mm dia, offset +/-{e:.2f} mm",
        "coupling_stub": "Input stub for your coupling: {d:.2f} mm dia, "
                         "reserved length {l:.2f} mm",
        "coupling_shaft_hole": "Input shaft center hole: {d:.2f} mm dia",
        "coupling_roller": "Roller: {d:.2f} mm dia (R {r:.2f}) at pitch {pcd:.2f}",
        "coupling_roller_pin": "Roller pin: {d:.2f} mm dia at pitch {pcd:.2f}",
        "diagram_view_top": "Top view",
        "part_assembly": "Assembly section",
        "diagram_disc_profile": "PROFILE",
        "diagram_disc_output": "OUTPUT",
        "diagram_disc_bore": "BORE",
        "diagram_disc_refs": "PITCH / ENVELOPE / ROLLERS",
        "diagram_ring_annulus": "RING",
        "diagram_ring_pins": "RINGPINS",
        "diagram_ring_note": "roller chamber",
        "diagram_carrier_plate": "CARRIER",
        "diagram_carrier_pins": "CARRIERPINS",
        "diagram_carrier_hub": "HUB",
        "diagram_pinplate_plate": "PINPLATE",
        "diagram_pinplate_pins": "PINPLATEPINS",
        "diagram_pinplate_bore": "PINPLATE BORE",
        "diagram_journal": "JOURNAL",
        "diagram_stub": "SHAFT",
        "diagram_bearing_ref": "BEARING",
        "diagram_shaft_side": "Side view",
        "diagram_assembly_note": "Schematic section",
        "btn_refresh": "Refresh",
        "field_dual_disc": "2 cycloid discs (180 deg)",
        "field_torque": "Approx. torque T (N*m)",
        "torque_hint": "Enter approx. torque to generate the eccentric shaft",
        "field_shaft_hole": "Input shaft hole dia (mm)",
        "field_reserve": "Coupling reserve (mm)",
        "field_bearings": "Consider bearings",
        "bearing_seat_eccentric": "Eccentric bearing (shaft-disc)",
        "bearing_seat_output": "Output pin bushings (disc-carrier)",
        "field_bearing_id": "Bearing bore Ø ID (mm)",
        "field_bearing_od": "Bearing outside Ø OD (mm)",
        "param_info_title": "What each parameter does",
        "param_info_body": "2 cycloid discs: adds a second disc rotated 180/(Zp-1) degrees to balance "
                           "the eccentric load. It changes the load sharing, not the ratio.\n"
                           "Requested ratio i: the reduction you ask for (25 = 25 input turns per output "
                           "turn). It sets the roller count Zc — and it is the one value Scale does NOT "
                           "change.\n"
                           "D_max: maximum outside diameter allowed for the whole drive, in mm. It is the "
                           "base size before scaling.\n"
                           "Scale: multiplies every size in mm by the factor — discs, rollers, pins, bores "
                           "and the complete ring. 0.5 = half size, 2 = double. The reduction does not "
                           "change: it depends only on the roller count.\n"
                           "Allowed envelope: the label under Scale shows the ring outside diameter at the "
                           "current scale (the space the drive will occupy) and its bore diameter.\n"
                           "Roller radius Rr (advanced): radius of the fixed-ring rollers. Blank = "
                           "automatic. Bigger rollers spread the contact, but can break the undercut check "
                           "or touch neighbouring rollers.\n"
                           "Eccentricity e (advanced): how far the disc centre is offset inside the ring. "
                           "Lowering e does NOT shrink the drive: if e*Zp stops exceeding R, the profile "
                           "ends in a cusp. Shrink with Scale or a smaller D_max instead.\n"
                           "Rim t_rim (advanced): ring wall thickness outside the rollers. Blank = "
                           "automatic from D_max.\n"
                           "Output pins Z_out, Rd, r_pin (advanced): how rotation leaves the disc — how "
                           "many pins, on what circle radius, and how thick. Blank = automatic.\n"
                           "Tolerance (advanced): how far the real ratio may deviate from the requested one "
                           "before the ratio check fails. It changes only the verdict, not the geometry.\n"
                           "Alternatives to list: how many neighbouring ratios appear in the Alternatives "
                           "section. Information only.\n"
                           "Approx. torque: sizes only the eccentric input shaft and its checks. Without "
                           "it, no shaft part is generated; everything else still works.\n"
                           "Input shaft hole: diameter of the centre bore in the input shaft. Blank = no "
                           "hole.\n"
                           "Coupling reserve: extra millimetres of shaft length left for your coupling. "
                           "Shaft part only.\n"
                           "Bearings (optional): unticked, the eccentric journal runs directly in the "
                           "disc bore with a small running clearance — no bearing wall is needed. Tick "
                           "'Consider bearings', pick where the bearing goes (eccentric seat between "
                           "input shaft and disc, or output pins) and enter the bore Ø ID and outside "
                           "Ø OD of a bearing you actually own. Those diameters are real sizes: Scale "
                           "does not shrink them. Eccentric: the journal is machined to the ID and the "
                           "disc bore must swallow the OD. Output pins: the pin takes the ID, the disc "
                           "hole takes the OD, and the radial play (OD-ID)/2 must cover eccentricity e.\n"
                           "Very small scales: almost everything scales in proportion, but the fixed 2 mm "
                           "margin in the output-pin fit check does not — below about 0.3 that check can "
                           "fail. That is a real manufacturing warning: at that size the pin no longer "
                           "fits with margin.",
        "check_bore_fit": "Journal fits the disc bore",
        "check_journal_covers": "Journal covers the input shaft minimum",
        "check_journal_torsion": "Journal torsion under T_ecc",
        "check_shaft_hole_fit": "Input shaft center hole fits inside stub",
        "guidance_shaft_hole_fit": "Input shaft hole {d_hole:.2f} mm is "
                                   "larger than stub {d_in:.2f} mm: reduce "
                                   "hole diameter or raise torque.",
        "guidance_bore_fit": "The eccentric journal Ø{d_ecc:.2f} mm does "
                             "not fit the disc bore Ø{d_bore:.2f} mm: lower "
                             "the input torque or enlarge the design (a "
                             "larger e raises the bore).",
        "check_bearing_fit": "Bearing OD fits the disc bore",
        "guidance_bearing_fit": "Bearing OD {d_od:.2f} mm does not fit the "
                                "disc bore Ø{d_bore:.2f} mm: raise e for a "
                                "bigger bore or pick a smaller bearing.",
        "check_bushing_clear": "Output bushing play covers eccentricity",
        "guidance_bushing_clear": "Bushing radial play {play:.2f} mm is "
                                  "below eccentricity e = {e:.2f} mm: the "
                                  "pin cannot orbit inside the bushing — "
                                  "choose a bearing with a wider OD-ID.",
        "check_bushing_fit": "Output bushing hole fits the disc",
        "guidance_bushing_fit": "Bushing hole Ø{d_hole:.2f} mm at Rd "
                                "{rd:.2f} mm breaks out of the disc "
                                "(room {room:.2f} mm): pick a smaller OD "
                                "or a larger design.",
        "guidance_journal_small": "The journal {d_ecc:.2f} mm is smaller "
                                  "than the input shaft minimum "
                                  "{d_in:.2f} mm: lower the input torque.",
        "guidance_journal_torsion": "The journal works at {tau:.1f} MPa "
                                    "shear, above the {tau_allow:.0f} MPa "
                                    "allowable: enlarge the design or "
                                    "lower the input torque.",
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
        "field_scale": "Factor de escala (0.5 = mitad)",
        "ring_diameter_line": "Envolvente permitida: Ø{env_d:.1f} mm "
                              "(anillo; Ø{bore_d:.1f} mm interior)",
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
        "section_parts": "Piezas",
        "part_disc": "Disco cicloidal",
        "part_disc_1": "Disco cicloidal 1 (disco_1)",
        "part_disc_2": "Disco cicloidal 2 (disco_2)",
        "part_ring": "Corona fija",
        "part_carrier": "Portasalidas",
        "part_pinplate": "Placa de pines de rodillos",
        "part_shaft": "Eje excéntrico de entrada",
        "part_all": "Todas las piezas",
        "parts_no_torque": "Introduce el par de entrada (Avanzado) para "
                           "dimensionar el eje excéntrico; el portasalidas "
                           "y la corona no dependen de él.",
        "parts_shaft_line": "Eje excéntrico: fuste {d_in:.2f} mm, muñón "
                            "{d_ecc:.2f} mm, excentricidad {e:.2f} mm, "
                            "longitud {t:.1f} mm",
        "parts_shaft_dual_line": "Eje excéntrico doble: fuste {d_in:.2f} mm, "
                                 "2x muñón {d_ecc:.2f} mm a +/-{e:.2f} mm "
                                 "(180°), long. {t:.1f} mm",
        "parts_carrier_line": "Portasalidas: placa {plate_r:.2f} mm, {z} "
                              "pines de {pin_r:.2f} mm a {pcd:.2f} mm",
        "parts_ring_line": "Corona fija: interior {inner_r:.2f} mm, "
                           "exterior {outer_r:.2f} mm, {z} rodillos de "
                           "{pin_r:.2f} mm",
        "parts_pinplate_line": "Placa de pines de rodillos: placa "
                               "{plate_r:.2f} mm, taladro {bore_r:.2f} mm, "
                               "{z} pines de {pin_r:.2f} mm a {pcd:.2f} mm",
        "parts_coupling_title": "Tabla de acople (acople a diseño del usuario)",
        "coupling_bore": "Taladro del disco: {d:.2f} mm de diámetro "
                         "(R {r:.2f})",
        "coupling_bearing": "Rodamiento excéntrico: interior {idd:.2f} mm, "
                            "exterior {od:.2f} mm, ancho {w:.2f} mm",
        "coupling_journal": "Muñón excéntrico: {d:.2f} mm de diámetro, "
                            "excentricidad {e:.2f} mm",
        "coupling_journal_dual": "Doble muñón excéntrico (180°): {d:.2f} mm "
                                 "de diámetro, excentricidad +/-{e:.2f} mm",
        "coupling_stub": "Fuste de entrada para tu acople: {d:.2f} mm de "
                         "diámetro, longitud reservada {l:.2f} mm",
        "coupling_shaft_hole": "Orificio central eje de entrada: {d:.2f} mm "
                               "de diámetro",
        "coupling_roller": "Rodillo: {d:.2f} mm de diámetro (R {r:.2f}) en paso {pcd:.2f}",
        "coupling_roller_pin": "Pin de rodillo: {d:.2f} mm de diámetro en paso {pcd:.2f}",
        "diagram_view_top": "Vista superior",
        "part_assembly": "Conjunto en corte",
        "diagram_disc_profile": "PROFILE",
        "diagram_disc_output": "OUTPUT",
        "diagram_disc_bore": "BORE",
        "diagram_disc_refs": "PITCH / ENVELOPE / ROLLERS",
        "diagram_ring_annulus": "RING",
        "diagram_ring_pins": "RINGPINS",
        "diagram_ring_note": "cámara de rodillos",
        "diagram_carrier_plate": "CARRIER",
        "diagram_carrier_pins": "CARRIERPINS",
        "diagram_carrier_hub": "HUB",
        "diagram_pinplate_plate": "PINPLATE",
        "diagram_pinplate_pins": "PINPLATEPINS",
        "diagram_pinplate_bore": "PINPLATE BORE",
        "diagram_journal": "JOURNAL",
        "diagram_stub": "SHAFT",
        "diagram_bearing_ref": "BEARING",
        "diagram_shaft_side": "Vista lateral",
        "diagram_assembly_note": "Corte esquemático",
        "btn_refresh": "Actualizar",
        "field_dual_disc": "2 discos cicloidales (180°)",
        "field_torque": "Torque aprox. T (N*m)",
        "torque_hint": "Ingresa un torque aprox. para generar el eje excéntrico",
        "field_shaft_hole": "Diám. eje entrada (orificio) (mm)",
        "field_reserve": "Reserva de acople (mm)",
        "field_bearings": "Considerar rodamientos",
        "bearing_seat_eccentric": "Rodamiento excéntrico (eje-disco)",
        "bearing_seat_output": "Casquillos de pines de salida (disco-portador)",
        "field_bearing_id": "Ø interior del rodamiento ID (mm)",
        "field_bearing_od": "Ø exterior del rodamiento OD (mm)",
        "param_info_title": "Para qué sirve cada parámetro",
        "param_info_body": "2 discos cicloidales: añade un segundo disco girado 180/(Zp-1) grados para "
                           "equilibrar la carga excéntrica. Cambia el reparto de fuerza, no la relación.\n"
                           "Relación pedida i: la reducción que pides (25 = 25 vueltas de entrada por "
                           "vuelta de salida). Fija el número de rodillos Zc, y es lo único que la Escala "
                           "NO cambia.\n"
                           "D_max: diámetro exterior máximo permitido para todo el reductor, en mm. Es el "
                           "tamaño base antes de escalar.\n"
                           "Escala: multiplica por el factor todas las medidas en mm —discos, rodillos, "
                           "pines, taladros y el anillo completo—. 0.5 = la mitad de tamaño, 2 = el doble. "
                           "La reducción no cambia: depende solo del número de rodillos.\n"
                           "Envolvente permitida: la etiqueta bajo Escala muestra el diámetro exterior del "
                           "anillo a la escala actual (el espacio que ocupará el reductor) y su diámetro "
                           "interior.\n"
                           "Radio de rodillo Rr (avanzado): radio de los rodillos del anillo fijo. Vacío = "
                           "automático. Más grande reparte mejor el contacto, pero puede romper el undercut "
                           "o tocar los rodillos vecinos.\n"
                           "Excentricidad e (avanzado): cuánto se desplaza el centro del disco dentro del "
                           "anillo. Bajar e NO achica el reductor: si e·Zp deja de superar a R, el perfil "
                           "termina en punta. Achica con Escala o bajando D_max.\n"
                           "Pared t_rim (avanzado): espesor del anillo por fuera de los rodillos. Vacío = "
                           "automático según D_max.\n"
                           "Pines de salida Z_out, Rd, r_pin (avanzado): por dónde sale el giro del disco "
                           "—cuántos pines, a qué radio y qué grosor—. Vacío = automático.\n"
                           "Tolerancia (avanzado): cuánto puede desviarse la relación real de la pedida "
                           "antes de que falle el check de relación. Solo cambia el veredicto, no la "
                           "geometría.\n"
                           "Alternativas a mostrar: cuántas relaciones vecinas aparecen en la sección de "
                           "alternativas. Solo informativo.\n"
                           "Torque aprox.: dimensiona solo el eje excéntrico de entrada y sus checks. Sin "
                           "torque no se genera la pieza del eje; el resto funciona igual.\n"
                           "Orificio del eje de entrada: diámetro del taladro central del eje. Vacío = sin "
                           "taladro.\n"
                           "Reserva de acople: milímetros extra de longitud de eje para tu acople. Solo "
                           "afecta a la pieza del eje.\n"
                           "Rodamientos (opcional): sin marcar, el muñón excéntrico gira directo en el "
                           "taladro del disco con un juego pequeño —no hace falta pared de rodamiento—. "
                           "Marca «Considerar rodamientos», elige dónde va (asiento excéntrico entre el "
                           "eje de entrada y el disco, o pines de salida) e ingresa el Ø interior ID y el "
                           "Ø exterior OD de un rodamiento que tengas. Esos diámetros son medidas "
                           "reales: la Escala no los reduce. Excéntrico: el muñón se mecaniza al ID y el "
                           "taladro del disco debe aceptar el OD. Pines de salida: el pin toma el ID, el "
                           "taladro del disco el OD, y el juego radial (OD-ID)/2 debe cubrir la "
                           "excentricidad e.\n"
                           "Escalas muy pequeñas: casi todo escala en proporción, pero el margen fijo de "
                           "2 mm del ajuste de pines de salida no: por debajo de ~0.3 ese check puede "
                           "fallar. Es un aviso real de fabricación: a ese tamaño el pin ya no cabe con "
                           "margen.",
        "check_bore_fit": "El muñón cabe en el taladro del disco",
        "check_journal_covers": "El muñón cubre el mínimo del fuste de entrada",
        "check_journal_torsion": "Torsión del muñón bajo T_ecc",
        "check_shaft_hole_fit": "El orificio del eje de entrada cabe en el fuste",
        "guidance_shaft_hole_fit": "El orificio de {d_hole:.2f} mm supera el "
                                   "fuste de {d_in:.2f} mm: reduce el diámetro "
                                   "o aumenta el torque.",
        "guidance_bore_fit": "El muñón excéntrico de Ø{d_ecc:.2f} mm no "
                             "cabe en el taladro del disco de "
                             "Ø{d_bore:.2f} mm: baja el torque o agranda "
                             "el diseño (una e mayor agranda el taladro).",
        "check_bearing_fit": "El OD del rodamiento cabe en el taladro del disco",
        "guidance_bearing_fit": "El OD del rodamiento de {d_od:.2f} mm no "
                                "cabe en el taladro del disco de "
                                "Ø{d_bore:.2f} mm: sube e para un taladro "
                                "mayor o elige un rodamiento más chico.",
        "check_bushing_clear": "El juego del casquillo de salida cubre la excentricidad",
        "guidance_bushing_clear": "El juego radial del casquillo de "
                                  "{play:.2f} mm es menor que la "
                                  "excentricidad e = {e:.2f} mm: el pin no "
                                  "puede orbitar dentro del casquillo — "
                                  "elige un rodamiento con OD-ID mayor.",
        "check_bushing_fit": "El taladro del casquillo de salida cabe en el disco",
        "guidance_bushing_fit": "El taladro del casquillo Ø{d_hole:.2f} mm "
                                "en Rd {rd:.2f} mm rompe el disco "
                                "(espacio {room:.2f} mm): elige un OD "
                                "menor o un diseño más grande.",
        "guidance_journal_small": "El muñón de {d_ecc:.2f} mm es menor que "
                                  "el mínimo del fuste de entrada "
                                  "{d_in:.2f} mm: baja el par de entrada.",
        "guidance_journal_torsion": "El muñón trabaja a {tau:.1f} MPa de "
                                    "cortante, por encima del admisible de "
                                    "{tau_allow:.0f} MPa: agranda el diseño "
                                    "o baja el par de entrada.",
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
