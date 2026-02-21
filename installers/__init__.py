#!/usr/bin/env python3
# Korex - Installers Package Initialization

"""
Korex Installers Package
Contient les modules d'installation automatique :
- Installation des outils tiers (tool_installer)
- Gestion des dépendances (dependency_manager)
- Mise à jour automatique (update_checker)
"""

__version__ = "2.0"
__author__ = "Elfried YOBOUET"

from installers.tool_installer import ToolInstaller
from installers.dependency_manager import DependencyManager
from installers.update_checker import UpdateChecker

__all__ = [
    'ToolInstaller',
    'DependencyManager',
    'UpdateChecker'
]