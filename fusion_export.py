"""Generates a Fusion 360 API script that draws the cycloidal sketch.

The generated file is pure Python against the adsk API: a fitted spline
through the working profile points plus reference circles. It is run from
inside Fusion 360 (Utilities > ADD-INS > Scripts and Add-Ins); this
project only writes the file, with no external dependencies of its own.
"""
