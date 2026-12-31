#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template 06: `clean-transcript` — Two-Pass Navigable Transcript by Chapters.
Palette: Book Cream (#FAF8F5), Charcoal Text (#18181B), Navy Links (#1E3A5F), Ochre Chapter Badges (#C26D3A).
Features: Automatic STT terminology cleanup dictionary, 2-pass build via PyMuPDF (`fitz`) to resolve exact
page numbers for the clickable Table of Contents, and `↑ к оглавлению` navigation links in every chapter.
Standalone template module.
"""
import runpy
from pathlib import Path

REFERENCE_BUILDER = None

if __name__ == "__main__":
    runpy.run_path(str(REFERENCE_BUILDER), run_name="__main__")
