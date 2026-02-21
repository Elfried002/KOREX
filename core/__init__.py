#!/usr/bin/env python3
# Korex - Core package initialization
# Version 2.0 avec support des nouvelles intégrations

"""
Korex Core Package
Contient les composants essentiels du framework :
- Menu interactif
- Mode commande unique
- Système d'aide
- Gestionnaire de configuration
- Gestionnaire de sessions
"""

__version__ = "2.0"
__author__ = "ELFried YOBOUET"

from core.menu import InteractiveMenu
from core.command_mode import CommandMode
from core.help_system import HelpSystem
from core.config_manager import ConfigManager
from core.session import SessionManager

# Ce qui est accessible quand on importe core
__all__ = [
    'InteractiveMenu',
    'CommandMode', 
    'HelpSystem',
    'ConfigManager',
    'SessionManager'
]