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
        "field_ratio": "Requested ratio i",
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
