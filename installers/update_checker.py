#!/usr/bin/env python3
# Korex - Update Checker
# Vérifie les mises à jour de Korex et des outils

import os
import sys
import json
import subprocess
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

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

class UpdateChecker:
    """
    Vérificateur de mises à jour pour Korex
    - Vérifie la version de Korex sur GitHub
    - Vérifie les versions des outils installés
    - Propose les mises à jour
    """
    
    def __init__(self):
        """Initialise le vérificateur de mises à jour"""
        self.github_repo = "Elfried002/KOREX"
        self.github_api = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
        self.current_version = "1.0"
        self.last_check_file = os.path.expanduser("~/.korex/last_update_check")
        self.update_available = False
        self.latest_version = None
        self.changelog = None
    
    def get_current_version(self) -> str:
        """
        Récupère la version actuelle de Korex
        
        Returns:
            str: Version actuelle
        """
        # Lire depuis le fichier de version
        version_file = "/usr/share/korex/VERSION"
        if os.path.exists(version_file):
            with open(version_file, 'r') as f:
                return f.read().strip()
        
        # Fallback
        return self.current_version
    
    def check_github_version(self) -> Optional[Dict]:
        """
        Vérifie la dernière version sur GitHub
        
        Returns:
            Optional[Dict]: Informations sur la dernière version
        """
        try:
            response = requests.get(self.github_api, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return {
                    'version': data['tag_name'].lstrip('v'),
                    'name': data['name'],
                    'body': data['body'],
                    'published_at': data['published_at'],
                    'html_url': data['html_url']
                }
            else:
                print_warning(f"GitHub API retourne {response.status_code}")
                return None
        except Exception as e:
            print_warning(f"Impossible de vérifier GitHub: {e}")
            return None
    
    def compare_versions(self, version1: str, version2: str) -> int:
        """
        Compare deux versions (format x.y.z)
        
        Args:
            version1: Première version
            version2: Deuxième version
            
        Returns:
            int: -1 si v1 < v2, 0 si égal, 1 si v1 > v2
        """
        def normalize(v):
            return [int(x) for x in v.split('.')]
        
        v1_parts = normalize(version1)
        v2_parts = normalize(version2)
        
        for i in range(max(len(v1_parts), len(v2_parts))):
            v1 = v1_parts[i] if i < len(v1_parts) else 0
            v2 = v2_parts[i] if i < len(v2_parts) else 0
            
            if v1 < v2:
                return -1
            elif v1 > v2:
                return 1
        
        return 0
    
    def should_check(self) -> bool:
        """
        Détermine si une vérification est nécessaire (1 fois par jour)
        
        Returns:
            bool: True si vérification nécessaire
        """
        if not os.path.exists(self.last_check_file):
            return True
        
        try:
            with open(self.last_check_file, 'r') as f:
                last_check = datetime.fromisoformat(f.read().strip())
            
            # Vérifier si plus de 24h ont passé
            return datetime.now() - last_check > timedelta(hours=24)
        except:
            return True
    
    def save_check_time(self):
        """Sauvegarde l'heure de la dernière vérification"""
        os.makedirs(os.path.dirname(self.last_check_file), exist_ok=True)
        with open(self.last_check_file, 'w') as f:
            f.write(datetime.now().isoformat())
    
    def check_for_updates(self, force: bool = False) -> bool:
        """
        Vérifie si des mises à jour sont disponibles
        
        Args:
            force (bool): Forcer la vérification même si déjà faite
            
        Returns:
            bool: True si mise à jour disponible
        """
        if not force and not self.should_check():
            return self.update_available
        
        print_info("🔍 Vérification des mises à jour...")
        
        # Version actuelle
        current = self.get_current_version()
        
        # Version GitHub
        github_info = self.check_github_version()
        
        if github_info:
            latest = github_info['version']
            self.latest_version = latest
            self.changelog = github_info['body']
            
            if self.compare_versions(current, latest) < 0:
                self.update_available = True
                print_info(f"Nouvelle version disponible: {current} → {latest}")
            else:
                print_success(f"Korex est à jour (version {current})")
                self.update_available = False
        
        self.save_check_time()
        return self.update_available
    
    def check_tool_versions(self) -> Dict[str, str]:
        """
        Vérifie les versions des outils installés
        
        Returns:
            Dict[str, str]: Outil -> version
        """
        tools = {
            'nmap': 'nmap --version',
            'msfvenom': 'msfvenom --version',
            'msfconsole': 'msfconsole --version',
            'python3': 'python3 --version',
            'git': 'git --version',
            'curl': 'curl --version',
            'wget': 'wget --version',
            'rustscan': 'rustscan --version',
            'masscan': 'masscan --version',
            'hydra': 'hydra --version',
            'upx': 'upx --version',
            'mcs': 'mcs --version'
        }
        
        versions = {}
        
        for tool, cmd in tools.items():
            try:
                result = subprocess.run(
                    cmd.split(),
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    # Extraire la première ligne
                    version_line = result.stdout.strip().split('\n')[0]
                    versions[tool] = version_line
                else:
                    versions[tool] = "Non installé"
            except:
                versions[tool] = "Erreur"
        
        return versions
    
    def display_update_info(self):
        """Affiche les informations de mise à jour"""
        if not self.update_available:
            print_success("Aucune mise à jour disponible")
            return
        
        print_info(f"\n📦 Mise à jour disponible: {self.latest_version}")
        print_info(f"📝 Changelog:\n{self.changelog}\n")
        
        print_info("Pour mettre à jour:")
        print("  git pull")
        print("  sudo ./install.sh")
    
    def perform_update(self) -> bool:
        """
        Effectue la mise à jour automatique
        
        Returns:
            bool: True si mise à jour réussie
        """
        if not self.update_available:
            print_info("Aucune mise à jour disponible")
            return True
        
        print_info("🚀 Mise à jour de Korex...")
        
        try:
            # Se placer dans le répertoire d'installation
            os.chdir("/usr/share/korex")
            
            # Sauvegarder la configuration utilisateur
            if os.path.exists("/etc/korex/korex.conf"):
                subprocess.run(["cp", "/etc/korex/korex.conf", "/tmp/korex.conf.bak"])
            
            # Git pull
            result = subprocess.run(["git", "pull"], capture_output=True, text=True)
            
            if result.returncode != 0:
                print_error(f"Git pull échoué: {result.stderr}")
                return False
            
            # Relancer l'installation
            subprocess.run(["sudo", "./install.sh"])
            
            print_success(f"Mise à jour vers {self.latest_version} terminée!")
            return True
            
        except Exception as e:
            print_error(f"Erreur mise à jour: {e}")
            return False
    
    def check_python_packages_updates(self) -> List[str]:
        """
        Vérifie les mises à jour des packages Python
        
        Returns:
            List[str]: Liste des packages à mettre à jour
        """
        updates = []
        
        try:
            venv_pip = "/usr/share/korex/venv/bin/pip"
            if not os.path.exists(venv_pip):
                return updates
            
            # Lister les packages obsolètes
            cmd = [venv_pip, "list", "--outdated", "--format=json"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                outdated = json.loads(result.stdout)
                for pkg in outdated:
                    updates.append(f"{pkg['name']} {pkg['version']} → {pkg['latest_version']}")
            
        except Exception as e:
            print_warning(f"Erreur vérification Python: {e}")
        
        return updates


# Point d'entrée
if __name__ == "__main__":
    checker = UpdateChecker()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--check":
            if checker.check_for_updates(force=True):
                checker.display_update_info()
            else:
                print_success("Korex est à jour")
        
        elif sys.argv[1] == "--update":
            if checker.check_for_updates(force=True):
                checker.perform_update()
            else:
                print_success("Déjà à jour")
        
        elif sys.argv[1] == "--tools":
            versions = checker.check_tool_versions()
            print_info("\n📊 Versions des outils:")
            for tool, version in versions.items():
                print(f"  {tool}: {version}")
    
    else:
        # Mode interactif
        print_info("""
╔═══════════════════════════════════════════════╗
║           VÉRIFICATEUR DE MISES À JOUR        ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Vérifier les mises à jour                ║
║  [2] Mettre à jour Korex                      ║
║  [3] Vérifier les versions des outils         ║
║  [4] Vérifier les packages Python             ║
║  [5] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            if checker.check_for_updates(force=True):
                checker.display_update_info()
            else:
                print_success("Korex est à jour")
        
        elif choice == "2":
            if checker.check_for_updates(force=True):
                checker.perform_update()
        
        elif choice == "3":
            versions = checker.check_tool_versions()
            print_info("\n📊 Versions des outils:")
            for tool, version in versions.items():
                print(f"  {tool}: {version}")
        
        elif choice == "4":
            updates = checker.check_python_packages_updates()
            if updates:
                print_info("📦 Mises à jour Python disponibles:")
                for update in updates:
                    print(f"  {update}")
            else:
                print_success("Tous les packages Python sont à jour")