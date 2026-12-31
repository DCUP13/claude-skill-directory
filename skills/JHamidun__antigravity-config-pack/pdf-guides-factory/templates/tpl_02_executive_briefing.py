#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template 02: `executive-briefing` — Editorial Magazine Atlas (HBR / Stripe Press style).
Palette: Warm Cream (#FAF7F2), Graphite (#171A21), Warm Ochre (#C26D3A), Deep Navy (#1E3A5F), Slate (#5860AB).
Typography: Source Serif 4 + Inter + JetBrains Mono.
Components: 2-column paradigm comparison, A-D Scenario Decision Router, 5-act visual timeline, chapter cards with pull-quotes.
Standalone template module.
"""
import runpy
from pathlib import Path

REFERENCE_BUILDER = None

if __name__ == "__main__":
    runpy.run_path(str(REFERENCE_BUILDER), run_name="__main__")
