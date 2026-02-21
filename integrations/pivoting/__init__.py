#!/usr/bin/env python3
# Korex - Pivoting Tools Package Initialization

"""
Korex Pivoting Tools Package
Contient les intégrations avec les outils de pivoting :
- Chisel (chisel_manager)
- Ligolo-ng (ligolo_manager)
- SOCKS Proxy (socks_proxy)
"""

__version__ = "1.0"
__author__ = "Korex Team"

from integrations.pivoting.chisel_manager import ChiselManager
from integrations.pivoting.ligolo_manager import LigoloManager
from integrations.pivoting.socks_proxy import SocksProxy

__all__ = [
    'ChiselManager',
    'LigoloManager',
    'SocksProxy'
]