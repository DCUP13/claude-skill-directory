#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_styles_catalog_pdf.py — entry point for generating the 6-Page Visual Catalog of all 10 Styles.
Set PDF_CATALOG_BUILDER_PATH to a custom catalog builder script if overriding the default templates.
"""
import os
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    builder = os.environ.get("PDF_CATALOG_BUILDER_PATH", "")
    if not builder or not Path(builder).exists():
        print("Set PDF_CATALOG_BUILDER_PATH to your catalog builder script, or import templates/tpl_*.py directly.", file=sys.stderr)
        sys.exit(1)
    runpy.run_path(builder, run_name="__main__")
