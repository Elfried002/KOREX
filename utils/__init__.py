#!/usr/bin/env python3
# Korex - Utils package initialization
# Version 2.0 avec support des nouvelles fonctionnalités

"""
Korex Utils Package
Contient les utilitaires du framework :
- Vérification des dépendances
- Fonctions d'aide diverses
- Système de logging
- Wrapper sécurisé pour subprocess
- ASCII art et couleurs
"""

__version__ = "2.0"
__author__ = "Elfried YOBOUET"

from utils.deps import DependencyChecker
from utils.helpers import *
from utils.logger import Logger, log
from utils.subprocess_wrapper import safe_subprocess
from utils.ascii_art import *

# Ce qui est accessible quand on importe utils
__all__ = [
    'DependencyChecker',
    'Logger',
    'log',
    'safe_subprocess',
    # ascii_art functions
    'show_main_banner',
    'show_menu_header',
    'print_help_banner',
    'show_module_banner',
    'print_color',
    'clear_screen',
    'print_success',
    'print_error',
    'print_info',
    'print_warning',
    'print_table',
    'print_header',
    'print_separator',
    'print_bullet_point',
    # helpers functions
    'validate_ip',
    'validate_port',
    'validate_domain',
    'validate_cidr',
    'get_timestamp',
    'ensure_dir',
    'human_readable_size',
    'extract_ips',
    'extract_domains',
    'random_string',
    'random_ip',
    'mask_ip',
    'parse_nmap_output',
    'parse_xml_output',
    'merge_dicts',
    'dict_to_json',
    'json_to_dict',
    'base64_encode',
    'base64_decode',
    'hex_encode',
    'hex_decode',
    'generate_mutex',
    'detect_os',
    'get_system_info',
    'check_port_open',
    'download_file',
    'upload_file',
    'create_temp_file',
    'clean_temp_files'
]