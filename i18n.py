"""Every user-facing sentence, in English and Spanish.

Shared by the calculation core and the interface so nothing is translated
twice or left behind. t(key, language, **values) falls back to the English
reference wording for unsupported language codes. Spanish is the default.
"""
