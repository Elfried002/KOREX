#!/usr/bin/env python3
# Korex - Evasion Tools Package Initialization

"""
Korex Evasion Tools Package
Contient les intégrations avec les outils d'évasion :
- AMSI.fail (amsi_fail_api)
- PEzor (pezor_wrapper)
- ScareCrow (scarecrow_wrapper)
"""

__version__ = "1.0"
__author__ = "Korex Team"

from integrations.evasion_tools.amsi_fail_api import AmsiFailAPI
from integrations.evasion_tools.pezor_wrapper import PEzorWrapper
from integrations.evasion_tools.scarecrow_wrapper import ScareCrowWrapper

__all__ = [
    'AmsiFailAPI',
    'PEzorWrapper',
    'ScareCrowWrapper'
]