#!/usr/bin/env python3
# Korex - Configuration Manager
# Version 2.0 avec support des nouvelles configurations

import os
import json
import configparser
from pathlib import Path
from utils.logger import log
from utils.ascii_art import print_color

class ConfigManager:
    """
    Gestionnaire de configuration pour Korex
    Charge et sauvegarde les configurations depuis:
    - /etc/korex/korex.conf (global)
    - ~/.korex/config.conf (utilisateur)
    """
    
    def __init__(self):
        """Initialisation du gestionnaire de configuration"""
        self.config = configparser.ConfigParser()
        self.global_config = "/etc/korex/korex.conf"
        self.user_config = os.path.expanduser("~/.korex/config.conf")
        self.tools_paths = {}
        
        # Charger les configurations
        self.load_all_configs()
    
    def load_all_configs(self):
        """Charge toutes les configurations disponibles"""
        
        # Configuration par défaut
        self.set_default_config()
        
        # Charger la config globale si elle existe
        if os.path.exists(self.global_config):
            self.config.read(self.global_config)
            print_color(f"[+] Configuration globale chargée: {self.global_config}", "blue")
        
        # Charger la config utilisateur si elle existe (écrase la globale)
        if os.path.exists(self.user_config):
            self.config.read(self.user_config)
            print_color(f"[+] Configuration utilisateur chargée: {self.user_config}", "green")
        
        # Charger les chemins des outils
        self.load_tools_paths()
    
    def set_default_config(self):
        """Définit la configuration par défaut"""
        
        # Section Générale
        self.config['GENERAL'] = {
            'version': '2.0',
            'install_dir': '/usr/share/korex',
            'user_dir': '~/.korex',
            'default_mode': 'interactive',
            'language': 'fr',
            'colors': 'true',
            'log_level': 'INFO',
            'log_file': '~/.korex/korex.log',
            'update_check': 'true'
        }
        
        # Section Paths
        self.config['PATHS'] = {
            'payload_dir': '/usr/share/korex/payloads',
            'report_dir': '/usr/share/korex/reports',
            'loot_dir': '/usr/share/korex/loot',
            'temp_dir': '/tmp/korex',
            'chart_dir': '/usr/share/korex/data/charts',
            'key_dir': '/usr/share/korex/data/keys',
            'tools_paths': '/usr/share/korex/config/tools_paths.json',
            'help_database': '/usr/share/korex/config/help_database.json',
            'tools_install_dir': '/opt/korex-tools',
            # Sous-répertoires pour les RATs
            'traditional_payload_dir': '/usr/share/korex/payloads/traditional',
            'modern_payload_dir': '/usr/share/korex/payloads/modern_c2',
            'fileless_payload_dir': '/usr/share/korex/payloads/fileless'
        }
        
        # Section Recon
        self.config['RECON'] = {
            'default_scanner': 'nmap',
            'quick_ports': '21,22,23,25,53,80,110,111,135,139,143,443,445,993,995,1723,3306,3389,5900,8080',
            'scan_delay': '1',
            'save_results': 'true',
            'rustscan_timeout': '60',
            'masscan_rate': '1000'
        }
        
        # Section Payload
        self.config['PAYLOAD'] = {
            'default_generator': 'msfvenom',
            'default_lhost': '127.0.0.1',
            'default_lport': '4444',
            'default_obfuscation': 'light',
            'default_format': 'exe',
            'clean_temp': 'true',
            'msfvenom_timeout': '30'
        }
        
        # Section Traditional RAT
        self.config['TRADITIONAL_RAT'] = {
            'compiler': 'mcs',
            'default_template': 'darkcomet',
            'default_mutex': 'KorexMutex',
            'enable_compression': 'true',
            'enable_anti_debug': 'false'
        }
        
        # Section Modern RAT
        self.config['MODERN_RAT'] = {
            'default_framework': 'metasploit',
            'default_beacon_sleep': '5',
            'default_beacon_jitter': '20',
            'enable_encryption': 'true',
            'enable_obfuscation': 'true'
        }
        
        # Section Fileless RAT
        self.config['FILELESS_RAT'] = {
            'default_technique': 'powershell',
            'default_amsi_bypass': 'true',
            'enable_powershell_obfuscation': 'true',
            'enable_wmi_persistence': 'false'
        }
        
        # Section C2
        self.config['C2'] = {
            'autostart_services': 'false',
            'msf_rpc_host': '127.0.0.1',
            'msf_rpc_port': '55553',
            'msf_rpc_user': 'msf',
            'msf_rpc_pass': 'randompassword',
            'empire_api_host': '127.0.0.1',
            'empire_api_port': '1337',
            'session_refresh': '5',
            'color_metasploit': 'red',
            'color_empire': 'blue',
            'color_covenant': 'green',
            'color_sliver': 'yellow',
            'color_mythic': 'purple'
        }
        
        # Section Sessions
        self.config['SESSIONS'] = {
            'default_command': 'whoami',
            'auto_download_passwords': 'true',
            'auto_download_hashes': 'true',
            'download_dir': '/usr/share/korex/loot',
            'session_history_size': '100',
            'auto_reconnect': 'false'
        }
        
        # Section Exploit
        self.config['EXPLOIT'] = {
            'default_vuln_scanner': 'nmap',
            'auto_exploits': 'eternalblue, bluekeep, smb_relay',
            'exploit_timeout': '300',
            'enable_bruteforce': 'true',
            'bruteforce_threads': '4'
        }
        
        # Section PostEx
        self.config['POSTEX'] = {
            'auto_enum': 'true',
            'auto_privesc_check': 'true',
            'mimikatz_args': 'privilege::debug sekurlsa::logonpasswords exit',
            'default_persistence': 'registry',
            'enable_bloodhound': 'true',
            'enable_rubeus': 'true',
            'enable_seatbelt': 'true'
        }
        
        # Section Report
        self.config['REPORT'] = {
            'default_format': 'html',
            'default_template': 'professional',
            'include_screenshots': 'true',
            'include_graphs': 'true',
            'html_template_dir': '/usr/share/korex/reporting/html_templates',
            'chart_width': '600',
            'chart_height': '400',
            'default_author': 'Korex User',
            'default_company': 'Pentest Team',
            'pdf_dpi': '300'
        }
        
        # Section Sliver
        self.config['SLIVER'] = {
            'server_host': '0.0.0.0',
            'server_port': '31337',
            'client_path': '/usr/bin/sliver-client',
            'enable_mtls': 'true',
            'enable_http': 'true',
            'enable_dns': 'false',
            'default_os': 'windows',
            'default_arch': 'amd64'
        }
        
        # Section Mythic
        self.config['MYTHIC'] = {
            'server_url': 'https://localhost:7443',
            'api_version': 'v1.4',
            'default_username': 'mythic',
            'default_password': 'mythic',
            'enable_ssl_verify': 'false',
            'default_payload_type': 'poseidon',
            'default_c2_profile': 'http'
        }
        
        # Section Covenant
        self.config['COVENANT'] = {
            'server_url': 'https://localhost:7443',
            'default_username': 'korex',
            'default_password': 'korex123',
            'use_docker': 'true',
            'default_listener_port': '443',
            'default_launcher_type': 'binary'
        }
        
        # Section Evasion
        self.config['EVASION'] = {
            'enable_amsi_bypass': 'true',
            'enable_etw_bypass': 'true',
            'enable_wldp_bypass': 'false',
            'default_pezor_techniques': 'unhook,antidebug,syscalls',
            'default_scarecrow_technique': 'standard',
            'amsi_fail_cache': 'true'
        }
        
        # Section Pivoting
        self.config['PIVOTING'] = {
            'chisel_path': '/usr/local/bin/chisel',
            'ligolo_proxy_port': '11601',
            'ligolo_agent_port': '11601',
            'enable_socks5': 'true',
            'socks_port': '1080',
            'enable_tun_interface': 'true',
            'tun_interface_name': 'ligolo'
        }
        
        # Section BloodHound
        self.config['BLOODHOUND'] = {
            'sharphound_path': '/opt/korex-tools/SharpHound/SharpHound.exe',
            'bloodhound_py_path': '/usr/bin/bloodhound-python',
            'neo4j_path': '/usr/bin/neo4j',
            'enable_neo4j': 'false',
            'default_collection_method': 'All',
            'auto_import': 'false'
        }
        
        # Section Rubeus
        self.config['RUBEUS'] = {
            'binary_path': '/opt/korex-tools/Rubeus/Rubeus.exe',
            'enable_kerberoast': 'true',
            'enable_asreproast': 'true',
            'enable_pass_the_ticket': 'true',
            'output_format': 'hashcat'
        }
        
        # Section Seatbelt
        self.config['SEATBELT'] = {
            'binary_path': '/opt/korex-tools/Seatbelt/Seatbelt.exe',
            'default_group': 'all',
            'json_output': 'true',
            'enable_all_commands': 'false'
        }
        
        # Section OpSec
        self.config['OPSEC'] = {
            'enable_beacon_jitter': 'true',
            'default_jitter_strategy': 'uniform',
            'default_jitter_percent': '20',
            'enable_domain_fronting': 'false',
            'default_cdn_provider': 'cloudfront',
            'enable_encryption': 'true',
            'default_encryption_algo': 'fernet',
            'enable_key_rotation': 'false',
            'key_rotation_interval': '86400',
            'key_lifetime': '604800'
        }
        
        # Section Beacon Jitter
        self.config['BEACON_JITTER'] = {
            'base_interval': '60',
            'jitter_percent': '20',
            'strategy': 'uniform',
            'min_interval': '10',
            'max_interval': '3600',
            'adaptive_factor': '0.1',
            'history_size': '100',
            'avoid_patterns': 'true'
        }
        
        # Section Domain Fronting
        self.config['DOMAIN_FRONTING'] = {
            'default_cdn': 'cloudfront',
            'default_target': 'www.google.com',
            'auto_rotate': 'false',
            'rotation_interval': '300',
            'verify_ssl': 'false',
            'timeout': '10'
        }
        
        # Section Encryption
        self.config['ENCRYPTION'] = {
            'symmetric_algo': 'fernet',
            'asymmetric_algo': 'rsa_oaep',
            'hash_algo': 'sha256',
            'key_size': '2048',
            'iterations': '100000',
            'salt_size': '16',
            'iv_size': '12',
            'tag_size': '16',
            'encoding': 'base64'
        }
        
        # Section Key Rotation
        self.config['KEY_ROTATION'] = {
            'enabled': 'false',
            'rotation_interval': '86400',
            'key_lifetime': '604800',
            'grace_period': '3600',
            'max_keys_per_type': '10',
            'auto_revoke': 'true',
            'notify_before': '3600',
            'schedule_time': '03:00',
            'key_types': 'symmetric,asymmetric'
        }
    
    def load_tools_paths(self):
        """Charge la configuration des chemins des outils"""
        tools_paths_file = self.get('PATHS', 'tools_paths')
        
        # Remplacer ~ par le chemin absolu
        if '~' in tools_paths_file:
            tools_paths_file = os.path.expanduser(tools_paths_file)
        
        if os.path.exists(tools_paths_file):
            try:
                with open(tools_paths_file, 'r') as f:
                    self.tools_paths = json.load(f)
            except Exception as e:
                print_color(f"[!] Erreur chargement tools_paths: {e}", "red")
                self.tools_paths = {}
    
    def get(self, section, key, fallback=None):
        """
        Récupère une valeur de configuration
        
        Args:
            section (str): Section de la config
            key (str): Clé à récupérer
            fallback: Valeur par défaut si non trouvée
        
        Returns:
            str: Valeur de configuration
        """
        try:
            return self.config.get(section, key, fallback=fallback)
        except:
            return fallback
    
    def get_int(self, section, key, fallback=0):
        """Récupère une valeur entière"""
        try:
            return self.config.getint(section, key, fallback=fallback)
        except:
            return fallback
    
    def get_bool(self, section, key, fallback=False):
        """Récupère une valeur booléenne"""
        try:
            return self.config.getboolean(section, key, fallback=fallback)
        except:
            return fallback
    
    def get_list(self, section, key, fallback=None):
        """Récupère une liste (séparée par des virgules)"""
        if fallback is None:
            fallback = []
        try:
            value = self.config.get(section, key, fallback='')
            if value:
                return [item.strip() for item in value.split(',')]
            return fallback
        except:
            return fallback
    
    def get_tool_path(self, tool_name):
        """
        Récupère le chemin d'un outil
        
        Args:
            tool_name (str): Nom de l'outil
        
        Returns:
            str: Chemin de l'outil ou None
        """
        try:
            return self.tools_paths['tools'][tool_name]['path']
        except:
            return None
    
    def save_user_config(self):
        """Sauvegarde la configuration utilisateur"""
        try:
            # Créer le répertoire utilisateur si nécessaire
            os.makedirs(os.path.dirname(self.user_config), exist_ok=True)
            
            with open(self.user_config, 'w') as f:
                self.config.write(f)
            
            print_color(f"[+] Configuration sauvegardée: {self.user_config}", "green")
            return True
        except Exception as e:
            print_color(f"[!] Erreur sauvegarde config: {e}", "red")
            return False