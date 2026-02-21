#!/usr/bin/env python3
# Korex - RATs subpackage initialization

"""
Korex RATs Subpackage
Contient les différents types de RATs :
- RATs traditionnels (DarkComet, njRAT style)
- RATs C2 modernes (Cobalt Strike, Metasploit style)
- RATs fileless (memory-resident)
"""

from modules.rats import traditional_rat
from modules.rats import modern_c2_rat
from modules.rats import fileless_rat

__all__ = [
    'traditional_rat',
    'modern_c2_rat',
    'fileless_rat'
]