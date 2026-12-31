#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template 01: `exec-sketch-hatched` — Black-and-Yellow Hatched Sketch by Code.
Uses `scripts/sketch_hatch_kit.py` for procedural SVG hatching (`<pattern>`),
double-pass rapidograph borders (`rough_rect`), yellow marker sweeps (`#FFD447`),
sketched arrows (`rough_arrow`), and stamps (`sketch_stamp`).
Standalone template module (use with scripts/sketch_hatch_kit.py).
"""
import runpy
from pathlib import Path

REFERENCE_BUILDER = None

if __name__ == "__main__":
    runpy.run_path(str(REFERENCE_BUILDER), run_name="__main__")
