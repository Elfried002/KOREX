#!/usr/bin/env python3
# Korex - Helper Functions
# Version 2.0 avec nouvelles fonctions utilitaires

import os
import re
import sys
import json
import random
import string
import hashlib
import ipaddress
import base64
import socket
import tempfile
import shutil
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple

# ============================================================================
# VALIDATION
# ============================================================================

def validate_ip(ip: str) -> bool:
    """
    Valide si une chaîne est une adresse IP valide
    
    Args:
        ip (str): Adresse IP à valider
        
    Returns:
        bool: True si IP valide
    """
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False


def validate_port(port: Union[int, str]) -> bool:
    """
    Valide si un port est valide (1-65535)
    
    Args:
        port: Port à valider
        
    Returns:
        bool: True si port valide
    """
    try:
        p = int(port)
        return 1 <= p <= 65535
    except (ValueError, TypeError):
        return False


def validate_domain(domain: str) -> bool:
    """
    Valide si une chaîne est un nom de domaine valide
    
    Args:
        domain: Nom de domaine à valider
        
    Returns:
        bool: True si domaine valide
    """
    pattern = r'^[a-zA-Z0-9][a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, domain) is not None


def validate_cidr(cidr: str) -> bool:
    """
    Valide si une chaîne est un CIDR valide
    
    Args:
        cidr: CIDR à valider (ex: 192.168.1.0/24)
        
    Returns:
        bool: True si CIDR valide
    """
    try:
        ipaddress.ip_network(cidr, strict=False)
        return True
    except ValueError:
        return False


def validate_ip_range(ip_range: str) -> bool:
    """
    Valide si une chaîne est un range IP valide (CIDR ou tiret)
    
    Args:
        ip_range: Range à valider (ex: 192.168.1.0/24 ou 192.168.1.1-254)
        
    Returns:
        bool: True si range valide
    """
    # Format CIDR
    if '/' in ip_range:
        return validate_cidr(ip_range)
    
    # Format avec tiret
    if '-' in ip_range:
        parts = ip_range.split('-')
        if len(parts) == 2:
            if validate_ip(parts[0]):
                # Dernier octet seulement ou IP complète
                last_part = parts[1]
                if last_part.isdigit() and 1 <= int(last_part) <= 255:
                    return True
                elif validate_ip(parts[1]):
                    return True
    
    # IP seule
    return validate_ip(ip_range)


# ============================================================================
# FICHIERS ET RÉPERTOIRES
# ============================================================================

def ensure_dir(path: str) -> str:
    """
    Crée un répertoire s'il n'existe pas
    
    Args:
        path (str): Chemin du répertoire
        
    Returns:
        str: Chemin absolu du répertoire
    """
    path = os.path.expanduser(path)
    os.makedirs(path, exist_ok=True)
    return path


def get_timestamp(format: str = "%Y%m%d_%H%M%S") -> str:
    """
    Retourne un timestamp formaté
    
    Args:
        format (str): Format du timestamp
        
    Returns:
        str: Timestamp
    """
    return datetime.now().strftime(format)


def human_readable_size(size: int) -> str:
    """
    Convertit une taille en bytes en format lisible
    
    Args:
        size (int): Taille en bytes
        
    Returns:
        str: Taille formatée (ex: 1.5 MB)
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def safe_filename(filename: str) -> str:
    """
    Nettoie un nom de fichier pour éviter les problèmes
    
    Args:
        filename (str): Nom de fichier à nettoyer
        
    Returns:
        str: Nom de fichier sécurisé
    """
    # Remplacer les caractères problématiques
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limiter la longueur
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:250] + ext
    return filename


def create_temp_file(suffix: str = ".tmp", prefix: str = "korex_") -> str:
    """
    Crée un fichier temporaire
    
    Args:
        suffix: Suffixe du fichier
        prefix: Préfixe du fichier
        
    Returns:
        str: Chemin du fichier temporaire
    """
    fd, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    os.close(fd)
    return path


def clean_temp_files(directory: str = "/tmp", pattern: str = "korex_*"):
    """
    Nettoie les fichiers temporaires
    
    Args:
        directory: Répertoire à nettoyer
        pattern: Pattern des fichiers à supprimer
    """
    import glob
    for f in glob.glob(os.path.join(directory, pattern)):
        try:
            os.remove(f)
        except:
            pass


# ============================================================================
# STRING ET GÉNÉRATION
# ============================================================================

def random_string(length: int = 8, chars: str = string.ascii_letters + string.digits) -> str:
    """
    Génère une chaîne aléatoire
    
    Args:
        length (int): Longueur de la chaîne
        chars (str): Caractères à utiliser
        
    Returns:
        str: Chaîne aléatoire
    """
    return ''.join(random.choice(chars) for _ in range(length))


def random_ip() -> str:
    """
    Génère une adresse IP aléatoire
    
    Returns:
        str: IP aléatoire
    """
    return f"{random.randint(1,254)}.{random.randint(0,254)}.{random.randint(0,254)}.{random.randint(1,254)}"


def random_mutex() -> str:
    """
    Génère un nom de mutex aléatoire pour RAT
    
    Returns:
        str: Nom de mutex (ex: Global\Korex_8f3a2b)
    """
    return f"Global\\Korex_{random_string(6)}"


def mask_ip(ip: str, mask_last: bool = True) -> str:
    """
    Masque une IP pour la confidentialité
    
    Args:
        ip (str): Adresse IP
        mask_last (bool): Masquer le dernier octet
        
    Returns:
        str: IP masquée
    """
    try:
        parts = ip.split('.')
        if len(parts) == 4:
            if mask_last:
                parts[3] = 'xxx'
            else:
                parts[0] = 'xxx'
            return '.'.join(parts)
    except:
        pass
    return ip


def extract_ips(text: str) -> List[str]:
    """
    Extrait les adresses IP d'un texte
    
    Args:
        text (str): Texte à analyser
        
    Returns:
        List[str]: Liste des IPs trouvées
    """
    pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
    return re.findall(pattern, text)


def extract_domains(text: str) -> List[str]:
    """
    Extrait les noms de domaine d'un texte
    
    Args:
        text (str): Texte à analyser
        
    Returns:
        List[str]: Liste des domaines trouvés
    """
    pattern = r'[a-zA-Z0-9][a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}'
    return re.findall(pattern, text)


# ============================================================================
# ENCODAGE / DÉCODAGE
# ============================================================================

def base64_encode(data: Union[str, bytes]) -> str:
    """
    Encode des données en base64
    
    Args:
        data: Données à encoder
        
    Returns:
        str: Données encodées
    """
    if isinstance(data, str):
        data = data.encode()
    return base64.b64encode(data).decode()


def base64_decode(data: str) -> str:
    """
    Décode des données base64
    
    Args:
        data: Données encodées
        
    Returns:
        str: Données décodées
    """
    return base64.b64decode(data).decode()


def hex_encode(data: Union[str, bytes]) -> str:
    """
    Encode des données en hexadécimal
    
    Args:
        data: Données à encoder
        
    Returns:
        str: Données encodées
    """
    if isinstance(data, str):
        data = data.encode()
    return data.hex()


def hex_decode(data: str) -> str:
    """
    Décode des données hexadécimales
    
    Args:
        data: Données encodées
        
    Returns:
        str: Données décodées
    """
    return bytes.fromhex(data).decode()


# ============================================================================
# PARSING
# ============================================================================

def parse_nmap_output(nmap_file: str) -> Dict[str, Any]:
    """
    Parse un fichier de sortie Nmap
    
    Args:
        nmap_file (str): Chemin du fichier .nmap ou .xml
        
    Returns:
        Dict: Structure avec les résultats
    """
    results = {
        'hosts': [],
        'scan_info': {}
    }
    
    if not os.path.exists(nmap_file):
        return results
    
    try:
        with open(nmap_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Extraire les hôtes
        host_pattern = r'Nmap scan report for ([\d\.]+)'
        hosts = re.findall(host_pattern, content)
        
        for host in hosts:
            host_info = {
                'ip': host,
                'hostname': '',
                'ports': [],
                'os': ''
            }
            
            # Chercher le hostname
            hostname_match = re.search(r'Nmap scan report for ([^\s]+) \(([\d\.]+)\)', content)
            if hostname_match and hostname_match.group(2) == host:
                host_info['hostname'] = hostname_match.group(1)
            
            # Extraire les ports
            port_pattern = r'(\d+)/tcp\s+open\s+(\S+)'
            ports = re.findall(port_pattern, content)
            
            for port, service in ports:
                host_info['ports'].append({
                    'port': int(port),
                    'service': service,
                    'state': 'open'
                })
            
            # Extraire l'OS
            os_match = re.search(r'OS: (.+)', content)
            if os_match:
                host_info['os'] = os_match.group(1)
            
            results['hosts'].append(host_info)
            
    except Exception as e:
        pass
    
    return results


def parse_xml_output(xml_file: str) -> Dict[str, Any]:
    """
    Parse un fichier XML (pour les résultats d'outils)
    
    Args:
        xml_file: Chemin du fichier XML
        
    Returns:
        Dict: Données parsées
    """
    import xml.etree.ElementTree as ET
    
    if not os.path.exists(xml_file):
        return {}
    
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Conversion simple en dict
        def elem_to_dict(elem):
            result = {}
            for child in elem:
                if len(child) > 0:
                    result[child.tag] = elem_to_dict(child)
                else:
                    result[child.tag] = child.text
            return result
        
        return {root.tag: elem_to_dict(root)}
        
    except Exception as e:
        return {'error': str(e)}


# ============================================================================
# CONVERSION ET FORMATAGE
# ============================================================================

def dict_to_json(data: Dict, pretty: bool = True) -> str:
    """
    Convertit un dictionnaire en JSON
    
    Args:
        data (Dict): Données à convertir
        pretty (bool): Formatage joli
        
    Returns:
        str: Chaîne JSON
    """
    if pretty:
        return json.dumps(data, indent=2, default=str, ensure_ascii=False)
    return json.dumps(data, default=str, ensure_ascii=False)


def json_to_dict(json_str: str) -> Dict:
    """
    Convertit une chaîne JSON en dictionnaire
    
    Args:
        json_str: Chaîne JSON
        
    Returns:
        Dict: Dictionnaire
    """
    return json.loads(json_str)


def merge_dicts(dict1: Dict, dict2: Dict, overwrite: bool = True) -> Dict:
    """
    Fusionne deux dictionnaires récursivement
    
    Args:
        dict1 (Dict): Dictionnaire de base
        dict2 (Dict): Dictionnaire à fusionner
        overwrite (bool): Écraser les valeurs existantes
        
    Returns:
        Dict: Dictionnaire fusionné
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value, overwrite)
        elif key not in result or overwrite:
            result[key] = value
    
    return result


# ============================================================================
# HASH ET SÉCURITÉ
# ============================================================================

def hash_file(filepath: str, algorithm: str = 'sha256') -> str:
    """
    Calcule le hash d'un fichier
    
    Args:
        filepath (str): Chemin du fichier
        algorithm (str): Algorithme (md5, sha1, sha256, sha512)
        
    Returns:
        str: Hash du fichier
    """
    hash_func = getattr(hashlib, algorithm, hashlib.sha256)()
    
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_func.update(chunk)
    
    return hash_func.hexdigest()


def hash_string(text: str, algorithm: str = 'sha256') -> str:
    """
    Calcule le hash d'une chaîne
    
    Args:
        text (str): Texte à hasher
        algorithm (str): Algorithme
        
    Returns:
        str: Hash
    """
    hash_func = getattr(hashlib, algorithm, hashlib.sha256)()
    hash_func.update(text.encode('utf-8'))
    return hash_func.hexdigest()


# ============================================================================
# RÉSEAU
# ============================================================================

def check_port_open(host: str, port: int, timeout: float = 2.0) -> bool:
    """
    Vérifie si un port est ouvert
    
    Args:
        host: Hôte cible
        port: Port à vérifier
        timeout: Timeout en secondes
        
    Returns:
        bool: True si port ouvert
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False


def download_file(url: str, dest_path: Optional[str] = None) -> Optional[str]:
    """
    Télécharge un fichier depuis une URL
    
    Args:
        url: URL du fichier
        dest_path: Chemin de destination (optionnel)
        
    Returns:
        Optional[str]: Chemin du fichier téléchargé
    """
    if not dest_path:
        filename = os.path.basename(url.split('?')[0])
        if not filename:
            filename = f"download_{get_timestamp()}"
        dest_path = os.path.join("/tmp", filename)
    
    try:
        urllib.request.urlretrieve(url, dest_path)
        return dest_path
    except:
        return None


# ============================================================================
# SYSTÈME
# ============================================================================

def is_root() -> bool:
    """Vérifie si le script est exécuté en root"""
    return os.geteuid() == 0


def get_platform() -> str:
    """Retourne la plateforme d'exécution"""
    if sys.platform.startswith('linux'):
        return 'linux'
    elif sys.platform == 'darwin':
        return 'macos'
    elif sys.platform == 'win32':
        return 'windows'
    return sys.platform


def detect_os() -> str:
    """
    Détecte le système d'exploitation
    
    Returns:
        str: 'windows', 'linux', 'macos', ou 'unknown'
    """
    platform = get_platform()
    
    if platform == 'linux':
        # Détection plus précise
        if os.path.exists('/etc/kali-release'):
            return 'kali'
        elif os.path.exists('/etc/debian_version'):
            return 'debian'
        elif os.path.exists('/etc/redhat-release'):
            return 'redhat'
        return 'linux'
    
    return platform


def get_system_info() -> Dict[str, str]:
    """
    Récupère des informations système
    
    Returns:
        Dict: Informations système
    """
    info = {
        'platform': get_platform(),
        'hostname': socket.gethostname(),
        'user': os.getenv('USER', 'unknown'),
        'cwd': os.getcwd()
    }
    
    # Ajouter des infos spécifiques
    if get_platform() == 'linux':
        try:
            with open('/etc/os-release', 'r') as f:
                for line in f:
                    if 'PRETTY_NAME' in line:
                        info['os'] = line.split('=')[1].strip().strip('"')
                        break
        except:
            info['os'] = 'Linux'
    
    return info


# ============================================================================
# NOUVELLES FONCTIONS POUR LES RATS
# ============================================================================

def ps1_to_base64(ps_code: str) -> str:
    """
    Convertit un script PowerShell en base64 pour exécution -Enc
    
    Args:
        ps_code (str): Code PowerShell
        
    Returns:
        str: Script encodé en base64
    """
    ps_bytes = ps_code.encode('utf-16le')
    return base64.b64encode(ps_bytes).decode('ascii')


def generate_mutex() -> str:
    """
    Génère un nom de mutex aléatoire pour RAT
    
    Returns:
        str: Nom de mutex
    """
    return f"KorexMutex_{random_string(8)}"


def csharp_escape_string(code: str) -> str:
    """
    Échappe une chaîne pour l'utiliser dans du code C#
    
    Args:
        code (str): Chaîne à échapper
        
    Returns:
        str: Chaîne échappée
    """
    return code.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r')


def detect_compiler() -> Optional[str]:
    """
    Détecte le compilateur C# disponible
    
    Returns:
        Optional[str]: 'mcs', 'csc', ou None
    """
    if shutil.which('mcs'):
        return 'mcs'
    elif shutil.which('csc'):
        return 'csc'
    return None


# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    # Tests simples
    print("=== Tests Helpers v2.0 ===\n")
    
    print(f"validate_ip('192.168.1.1'): {validate_ip('192.168.1.1')}")
    print(f"validate_domain('google.com'): {validate_domain('google.com')}")
    print(f"validate_cidr('192.168.1.0/24'): {validate_cidr('192.168.1.0/24')}")
    print(f"random_string(10): {random_string(10)}")
    print(f"random_ip(): {random_ip()}")
    print(f"random_mutex(): {random_mutex()}")
    print(f"base64_encode('test'): {base64_encode('test')}")
    print(f"hash_string('test'): {hash_string('test')[:16]}...")
    print(f"human_readable_size(1234567): {human_readable_size(1234567)}")
    print(f"get_platform(): {get_platform()}")
    print(f"detect_os(): {detect_os()}")
    print(f"is_root(): {is_root()}")
    print(f"detect_compiler(): {detect_compiler()}")