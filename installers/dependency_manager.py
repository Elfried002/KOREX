#!/usr/bin/env python3
# Korex - Dependency Manager
# Version avec import conditionnel de pkg_resources

import os
import sys
import subprocess
from typing import List, Dict, Tuple, Optional

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp
except ImportError:
    def print_success(msg): print(f"✅ {msg}")
    def print_error(msg): print(f"❌ {msg}")
    def print_info(msg): print(f"ℹ️ {msg}")
    def print_warning(msg): print(f"⚠️ {msg}")
    def get_timestamp(): 
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")

# Import conditionnel de pkg_resources
try:
    import pkg_resources
    PKG_RESOURCES_AVAILABLE = True
except ImportError:
    PKG_RESOURCES_AVAILABLE = False
    pkg_resources = None
    print_warning("Module 'pkg_resources' non disponible (setuptools manquant). Vérification des versions limitée.")

class DependencyManager:
    """
    Gestionnaire de dépendances pour Korex
    - Installation des paquets Python
    - Installation des paquets système
    - Vérification des versions
    - Mise à jour des dépendances
    """
    
    def __init__(self):
        """Initialise le gestionnaire de dépendances"""
        self.python_deps = self._load_requirements()
        self.system_deps = self._get_system_deps()
        self.log_file = f"/tmp/korex_deps_{get_timestamp()}.log"
        
        # Dépendances Python optionnelles
        self.optional_python_deps = {
            'weasyprint': '60.2',
            'paramiko': '3.4.0',
            'cryptography': '42.0.5',
            'orjson': '3.9.15',
            'beautifulsoup4': '4.12.3',
            'lxml': '5.1.0',
            'psutil': '5.9.8',
            'PySocks': '1.7.1',
            'netifaces': '0.11.0',
            'schedule': '1.2.0'
        }
    
    def _load_requirements(self) -> Dict[str, str]:
        """Charge les dépendances depuis requirements.txt"""
        deps = {}
        req_file = "/usr/share/korex/requirements.txt"
        
        if not os.path.exists(req_file):
            req_file = "requirements.txt"  # Fallback
        
        if os.path.exists(req_file):
            with open(req_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '==' in line:
                            pkg, ver = line.split('==')
                            deps[pkg.strip()] = ver.strip()
                        elif '>=' in line:
                            pkg, ver = line.split('>=')
                            deps[pkg.strip()] = ver.strip()
        
        return deps
    
    def _get_system_deps(self) -> Dict[str, str]:
        """Définit les dépendances système nécessaires"""
        return {
            'python3': 'python3',
            'python3-pip': 'python3-pip',
            'python3-venv': 'python3-venv',
            'nmap': 'nmap',
            'metasploit-framework': 'metasploit-framework',
            'masscan': 'masscan',
            'hydra': 'hydra',
            'medusa': 'medusa',
            'upx': 'upx',
            'curl': 'curl',
            'wget': 'wget',
            'git': 'git',
            'jq': 'jq',
            'mono-complete': 'mono-complete',
            'libssl-dev': 'libssl-dev',
            'libffi-dev': 'libffi-dev',
            'python3-dev': 'python3-dev',
            'build-essential': 'build-essential',
            # Pour weasyprint
            'python3-cairo': 'python3-cairo',
            'python3-pango': 'python3-pango',
            'libpango-1.0-0': 'libpango-1.0-0',
            'libharfbuzz0b': 'libharfbuzz0b'
        }
    
    def log(self, message: str, level: str = "info"):
        """Écrit dans le fichier de log"""
        with open(self.log_file, 'a') as f:
            f.write(f"[{level.upper()}] {message}\n")
    
    def check_python_package(self, package: str, version: Optional[str] = None) -> bool:
        """
        Vérifie si un package Python est installé
        
        Args:
            package (str): Nom du package
            version (str, optional): Version requise
            
        Returns:
            bool: True si installé
        """
        # Essayer d'abord avec pkg_resources
        if PKG_RESOURCES_AVAILABLE:
            try:
                dist = pkg_resources.get_distribution(package)
                if version:
                    return dist.version == version
                return True
            except:
                pass
        
        # Fallback: essayer un import simple
        try:
            __import__(package)
            return True
        except ImportError:
            return False
    
    def check_system_package(self, package: str) -> bool:
        """
        Vérifie si un package système est installé
        
        Args:
            package (str): Nom du package
            
        Returns:
            bool: True si installé
        """
        try:
            # Vérifier avec dpkg
            result = subprocess.run(
                ["dpkg", "-l", package],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False
    
    def install_python_package(self, package: str, version: Optional[str] = None) -> bool:
        """
        Installe un package Python
        
        Args:
            package (str): Nom du package
            version (str, optional): Version spécifique
            
        Returns:
            bool: True si installation réussie
        """
        try:
            # Utiliser pip du virtualenv s'il existe
            venv_pip = "/usr/share/korex/venv/bin/pip"
            if os.path.exists(venv_pip):
                pip_cmd = venv_pip
            else:
                pip_cmd = "pip3"
            
            if version:
                cmd = [pip_cmd, "install", f"{package}=={version}"]
            else:
                cmd = [pip_cmd, "install", package]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.log(f"Package Python installé: {package}")
                return True
            else:
                self.log(f"Échec installation {package}: {result.stderr}", "error")
                return False
                
        except Exception as e:
            self.log(f"Erreur installation {package}: {e}", "error")
            return False
    
    def install_system_package(self, package: str) -> bool:
        """
        Installe un package système
        
        Args:
            package (str): Nom du package
            
        Returns:
            bool: True si installation réussie
        """
        try:
            cmd = ["sudo", "apt", "install", "-y", "-qq", package]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.log(f"Package système installé: {package}")
                return True
            else:
                self.log(f"Échec installation {package}: {result.stderr}", "error")
                return False
                
        except Exception as e:
            self.log(f"Erreur installation {package}: {e}", "error")
            return False
    
    def check_all_python(self) -> Dict[str, bool]:
        """
        Vérifie tous les packages Python
        
        Returns:
            Dict[str, bool]: État des packages
        """
        status = {}
        
        print_info("📦 Vérification des packages Python...")
        
        for package, version in self.python_deps.items():
            if self.check_python_package(package, version):
                status[package] = True
                print_success(f"  {package}=={version} ✓")
            else:
                status[package] = False
                print_error(f"  {package}=={version} ✗")
        
        return status
    
    def check_all_system(self) -> Dict[str, bool]:
        """
        Vérifie tous les packages système
        
        Returns:
            Dict[str, bool]: État des packages
        """
        status = {}
        
        print_info("📦 Vérification des packages système...")
        
        for package in self.system_deps.values():
            if self.check_system_package(package):
                status[package] = True
                print_success(f"  {package} ✓")
            else:
                status[package] = False
                print_error(f"  {package} ✗")
        
        return status
    
    def install_missing_python(self) -> Tuple[List[str], List[str]]:
        """
        Installe les packages Python manquants
        
        Returns:
            Tuple[List[str], List[str]]: (installés, échoués)
        """
        installed = []
        failed = []
        
        print_info("📦 Installation des packages Python manquants...")
        
        for package, version in self.python_deps.items():
            if not self.check_python_package(package, version):
                if self.install_python_package(package, version):
                    installed.append(package)
                else:
                    failed.append(package)
        
        return installed, failed
    
    def install_missing_system(self) -> Tuple[List[str], List[str]]:
        """
        Installe les packages système manquants
        
        Returns:
            Tuple[List[str], List[str]]: (installés, échoués)
        """
        installed = []
        failed = []
        
        print_info("📦 Installation des packages système manquants...")
        
        # Mettre à jour les dépôts
        subprocess.run(["sudo", "apt", "update"], capture_output=True)
        
        for package in self.system_deps.values():
            if not self.check_system_package(package):
                if self.install_system_package(package):
                    installed.append(package)
                else:
                    failed.append(package)
        
        return installed, failed
    
    def install_optional_package(self, package: str) -> bool:
        """
        Installe un package Python optionnel
        
        Args:
            package (str): Nom du package
            
        Returns:
            bool: True si installé
        """
        if package not in self.optional_python_deps:
            print_error(f"Package optionnel inconnu: {package}")
            return False
        
        version = self.optional_python_deps[package]
        
        print_info(f"Installation optionnelle: {package}=={version}")
        
        if self.check_python_package(package, version):
            print_success(f"{package} déjà installé")
            return True
        
        # Installer les dépendances système spécifiques
        if package == "weasyprint":
            for sys_dep in ['python3-cairo', 'python3-pango', 'libpango-1.0-0', 'libharfbuzz0b']:
                self.install_system_package(sys_dep)
        
        return self.install_python_package(package, version)
    
    def upgrade_all(self) -> Tuple[List[str], List[str]]:
        """
        Met à jour tous les packages
        
        Returns:
            Tuple[List[str], List[str]]: (mis à jour, échoués)
        """
        upgraded = []
        failed = []
        
        print_info("📦 Mise à jour des packages...")
        
        # Mise à jour des packages système
        try:
            cmd = ["sudo", "apt", "upgrade", "-y", "-qq"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                upgraded.append("system_packages")
            else:
                failed.append("system_packages")
        except:
            failed.append("system_packages")
        
        # Mise à jour des packages Python
        venv_pip = "/usr/share/korex/venv/bin/pip"
        if os.path.exists(venv_pip):
            try:
                cmd = [venv_pip, "install", "--upgrade"] + list(self.python_deps.keys())
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    upgraded.extend(self.python_deps.keys())
                else:
                    failed.extend(self.python_deps.keys())
            except:
                failed.extend(self.python_deps.keys())
        
        return upgraded, failed


# Point d'entrée
if __name__ == "__main__":
    manager = DependencyManager()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--check":
            manager.check_all_python()
            manager.check_all_system()
        elif sys.argv[1] == "--install":
            manager.install_missing_python()
            manager.install_missing_system()
        elif sys.argv[1] == "--upgrade":
            manager.upgrade_all()
    else:
        # Mode interactif
        print_info("""
╔═══════════════════════════════════════════════╗
║         GESTIONNAIRE DE DÉPENDANCES           ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Vérifier toutes les dépendances          ║
║  [2] Installer les dépendances manquantes     ║
║  [3] Mettre à jour tout                       ║
║  [4] Installer un package optionnel           ║
║  [5] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            manager.check_all_python()
            manager.check_all_system()
        elif choice == "2":
            manager.install_missing_python()
            manager.install_missing_system()
        elif choice == "3":
            manager.upgrade_all()
        elif choice == "4":
            print_info("Packages optionnels: weasyprint, paramiko, cryptography, orjson, beautifulsoup4, lxml, psutil, PySocks, netifaces, schedule")
            pkg = input("Package à installer: ").strip()
            manager.install_optional_package(pkg)