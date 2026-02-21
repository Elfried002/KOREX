#!/usr/bin/env python3
# Korex - Reporting Package Initialization

"""
Korex Reporting Package
Contient les modules de génération de rapports :
- Générateur PDF (pdf_generator)
- Générateur de graphiques (chart_generator)
- Templates HTML (dossier html_templates)
"""

__version__ = "1.0"
__author__ = "Korex Team"

from reporting.pdf_generator import PDFGenerator
from reporting.html_templates.chart_generator import ChartGenerator

__all__ = [
    'PDFGenerator',
    'ChartGenerator'
]