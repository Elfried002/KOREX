#!/usr/bin/env python3
# Korex - Integrations Package Initialization

"""
Korex Integrations Package
Contient les intégrations avec les frameworks C2 modernes :
- Sliver C2 (sliver_api)
- Mythic C2 (mythic_api)
- Covenant C2 (covenant_api)
"""

__version__ = "1.0"
__author__ = "Korex Team"

from integrations.c2_frameworks.sliver_api import SliverAPI
from integrations.c2_frameworks.mythic_api import MythicAPI
from integrations.c2_frameworks.covenant_api import CovenantAPI

__all__ = [
    'SliverAPI',
    'MythicAPI',
    'CovenantAPI'
]