#!/usr/bin/env python3
# Korex - Modules package initialization

"""
Korex Modules Package
Contient tous les modules fonctionnels du framework :
- Reconnaissance (recon)
- Générateur de payloads (payload_factory)
- RATs traditionnels (rats.traditional_rat)
- RATs C2 modernes (rats.modern_c2_rat)
- RATs fileless (rats.fileless_rat)
- Contrôleur C2 (c2_controller)
- Agrégateur de sessions (session_aggregator)
- Exploitation (exploitation)
- Post-exploitation (postex)
- Générateur de rapports (report_engine)
"""

__version__ = "2.0"
__author__ = "Elfried YOBOUET"

# Exporter les modules
from modules import (
    recon,
    payload_factory,
    c2_controller,
    session_aggregator,
    exploitation,
    postex,
    report_engine
)

# Exporter les sous-modules RATs
from modules.rats import (
    traditional_rat,
    modern_c2_rat,
    fileless_rat
)

__all__ = [
    'recon',
    'payload_factory',
    'c2_controller',
    'session_aggregator',
    'exploitation',
    'postex',
    'report_engine',
    'traditional_rat',
    'modern_c2_rat',
    'fileless_rat'
]