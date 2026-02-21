#!/usr/bin/env python3
# Korex - OpSec Package Initialization

"""
Korex OpSec Package
Contient les modules de sécurité opérationnelle :
- Beacon jitter (beacon_jitter)
- Domain fronting (domain_fronting)
- Chiffrement (encryption)
- Rotation des clés (key_rotation)
"""

__version__ = "1.0"
__author__ = "Korex Team"

from opsec.beacon_jitter import BeaconJitter
from opsec.domain_fronting import DomainFronting
from opsec.encryption import EncryptionManager
from opsec.key_rotation import KeyRotation

__all__ = [
    'BeaconJitter',
    'DomainFronting',
    'EncryptionManager',
    'KeyRotation'
]