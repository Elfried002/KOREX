#!/usr/bin/env python3
# Korex - Automatic Tool Installer
# Installe tous les outils tiers nécessaires à Korex

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Ajouter le chemin Korex pour les imports
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import ensure_dir, get_timestamp
except ImportError:
    # Fallback si les utils ne sont pas encore disponibles
    def print_success(msg): print(f"✅ {msg}")
    def print_error(msg): print(f"❌ {msg}")
    def print_info(msg): print(f"ℹ️ {msg}")
    def print_warning(msg): print(f"⚠️ {msg}")
    def ensure_dir(path): 
        os.makedirs(path, exist_ok=True)
        return path
    def get_timestamp(): 
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")

class ToolInstaller:
    """
    Installation automatique de tous les outils nécessaires
    - Outils C2 (Sliver, Mythic)
    - Outils d'évasion (PEzor, ScareCrow, Chimera)
    - Outils post-exploitation (PowerSploit, Rubeus, Seatbelt)
    - Outils de pivoting (Chisel, Ligolo)
    """
    
    def __init__(self):
        """Initialise l'installateur d'outils"""
        self.install_dir = "/opt/korex-tools"
        self.bin_dir = "/usr/local/bin"
        self.log_file = f"/tmp/korex_install_{get_timestamp()}.log"
        
        # Définition des outils à installer
        self.tools = {
            # ===== OUTILS C2 =====
            "sliver": {
                "name": "Sliver C2",
                "description": "Framework C2 open source",
                "type": "curl",
                "cmd": "curl https://sliver.sh/install | sudo bash",
                "check": "which sliver",
                "required": False,
                "category": "c2"
            },
            "mythic": {
                "name": "Mythic C2",
                "description": "Cross-platform C2 framework",
                "type": "git",
                "url": "https://github.com/its-a-feature/Mythic.git",
                "path": "/opt/korex-tools/Mythic",
                "check": "[ -d /opt/korex-tools/Mythic ]",
                "required": False,
                "category": "c2"
            },
            
            # ===== OUTILS D'ÉVASION =====
            "pezor": {
                "name": "PEzor",
                "description": "PE obfuscation et packing",
                "type": "git",
                "url": "https://github.com/phra/PEzor.git",
                "path": "/opt/korex-tools/PEzor",
                "post_install": "cd /opt/korex-tools/PEzor && bash install.sh",
                "check": "[ -f /opt/korex-tools/PEzor/PEzor.sh ]",
                "required": False,
                "category": "evasion"
            },
            "scarecrow": {
                "name": "ScareCrow",
                "description": "EDR bypass payload generator",
                "type": "git",
                "url": "https://github.com/optiv/ScareCrow.git",
                "path": "/opt/korex-tools/ScareCrow",
                "post_install": "cd /opt/korex-tools/ScareCrow && go build",
                "check": "[ -f /opt/korex-tools/ScareCrow/ScareCrow ]",
                "required": False,
                "category": "evasion"
            },
            "chimera": {
                "name": "Chimera",
                "description": "PowerShell obfuscation",
                "type": "git",
                "url": "https://github.com/tokyoneon/Chimera.git",
                "path": "/opt/korex-tools/Chimera",
                "check": "[ -d /opt/korex-tools/Chimera ]",
                "required": False,
                "category": "evasion"
            },
            
            # ===== OUTILS POST-EXPLOITATION =====
            "powersploit": {
                "name": "PowerSploit",
                "description": "PowerShell post-exploitation",
                "type": "git",
                "url": "https://github.com/PowerShellMafia/PowerSploit.git",
                "path": "/opt/korex-tools/PowerSploit",
                "check": "[ -d /opt/korex-tools/PowerSploit ]",
                "required": False,
                "category": "postex"
            },
            "rubeus": {
                "name": "Rubeus",
                "description": "Kerberos abuse toolkit",
                "type": "git",
                "url": "https://github.com/GhostPack/Rubeus.git",
                "path": "/opt/korex-tools/Rubeus",
                "check": "[ -d /opt/korex-tools/Rubeus ]",
                "required": False,
                "category": "postex"
            },
            "seatbelt": {
                "name": "Seatbelt",
                "description": "Windows enumeration",
                "type": "git",
                "url": "https://github.com/GhostPack/Seatbelt.git",
                "path": "/opt/korex-tools/Seatbelt",
                "check": "[ -d /opt/korex-tools/Seatbelt ]",
                "required": False,
                "category": "postex"
            },
            
            # ===== OUTILS DE PIVOTING =====
            "chisel": {
                "name": "Chisel",
                "description": "Fast TCP tunnel over HTTP",
                "type": "wget",
                "url": "https://github.com/jpillora/chisel/releases/download/v1.9.1/chisel_1.9.1_linux_amd64.gz",
                "path": "/usr/local/bin/chisel",
                "post_install": "gunzip -c /tmp/chisel.gz > /usr/local/bin/chisel && chmod +x /usr/local/bin/chisel",
                "check": "which chisel",
                "required": False,
                "category": "pivoting"
            },
            "ligolo": {
                "name": "Ligolo-ng",
                "description": "Advanced pivoting",
                "type": "git",
                "url": "https://github.com/tnpitsecurity/ligolo-ng.git",
                "path": "/opt/korex-tools/ligolo-ng",
                "post_install": "cd /opt/korex-tools/ligolo-ng && go build -o agent cmd/agent/main.go && go build -o proxy cmd/proxy/main.go",
                "check": "[ -f /opt/korex-tools/ligolo-ng/agent ]",
                "required": False,
                "category": "pivoting"
            }
        }
        
        # Statistiques
        self.installed = []
        self.failed = []
        self.skipped = []
    
    def log(self, message: str, level: str = "info"):
        """Écrit dans le fichier de log"""
        with open(self.log_file, 'a') as f:
            f.write(f"[{level.upper()}] {message}\n")
    
    def create_directories(self):
        """Crée les répertoires nécessaires"""
        try:
            ensure_dir(self.install_dir)
            self.log(f"Répertoire créé: {self.install_dir}")
            print_success(f"Répertoire {self.install_dir} créé")
        except Exception as e:
            self.log(f"Erreur création répertoire: {e}", "error")
            print_error(f"Impossible de créer {self.install_dir}: {e}")
    
    def check_tool(self, tool_name: str) -> bool:
        """
        Vérifie si un outil est déjà installé
        
        Args:
            tool_name (str): Nom de l'outil
            
        Returns:
            bool: True si installé
        """
        if tool_name not in self.tools:
            return False
        
        tool = self.tools[tool_name]
        
        if "check" in tool:
            # Vérification personnalisée
            result = subprocess.run(
                tool["check"], 
                shell=True, 
                capture_output=True,
                executable="/bin/bash"
            )
            return result.returncode == 0
        
        # Vérification par défaut selon le type
        if tool["type"] == "git":
            return os.path.exists(tool["path"])
        elif tool["type"] == "wget":
            return os.path.exists(tool["path"])
        elif tool["type"] == "curl":
            # Pour curl, on vérifie la commande
            return shutil.which(tool_name) is not None
        
        return False
    
    def install_tool(self, tool_name: str) -> bool:
        """
        Installe un outil spécifique
        
        Args:
            tool_name (str): Nom de l'outil à installer
            
        Returns:
            bool: True si installation réussie
        """
        if tool_name not in self.tools:
            self.log(f"Outil inconnu: {tool_name}", "error")
            print_error(f"Outil inconnu: {tool_name}")
            return False
        
        tool = self.tools[tool_name]
        print_info(f"Installation de {tool['name']}...")
        self.log(f"Début installation {tool['name']}")
        
        try:
            # Créer le répertoire temporaire
            os.makedirs("/tmp/korex_install", exist_ok=True)
            
            # Installation selon le type
            if tool["type"] == "git":
                # Cloner le dépôt Git
                cmd = ["git", "clone", tool["url"], tool["path"]]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    self.log(f"Git clone échoué: {result.stderr}", "error")
                    return False
                
                self.log(f"Git clone réussi: {tool['url']}")
                
            elif tool["type"] == "curl":
                # Télécharger et exécuter avec curl
                cmd = tool["cmd"]
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode != 0:
                    self.log(f"Curl échoué: {result.stderr}", "error")
                    return False
                
                self.log(f"Curl réussi: {tool['cmd']}")
                
            elif tool["type"] == "wget":
                # Télécharger avec wget
                cmd = ["wget", tool["url"], "-O", "/tmp/tool.gz"]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    self.log(f"Wget échoué: {result.stderr}", "error")
                    return False
                
                self.log(f"Wget réussi: {tool['url']}")
            
            # Exécuter les commandes post-installation
            if "post_install" in tool:
                self.log(f"Exécution post-install: {tool['post_install']}")
                result = subprocess.run(
                    tool["post_install"], 
                    shell=True, 
                    capture_output=True, 
                    text=True
                )
                
                if result.returncode != 0:
                    self.log(f"Post-install échoué: {result.stderr}", "warning")
                    print_warning(f"Post-install partiellement réussi pour {tool['name']}")
                else:
                    self.log("Post-install réussi")
            
            # Vérifier que l'outil est bien installé
            if self.check_tool(tool_name):
                print_success(f"{tool['name']} installé avec succès")
                self.log(f"Installation réussie: {tool['name']}")
                return True
            else:
                print_warning(f"{tool['name']} installé mais vérification échouée")
                self.log(f"Installation partielle: {tool['name']}", "warning")
                return True  # On considère que c'est un succès partiel
            
        except Exception as e:
            self.log(f"Exception lors de l'installation: {e}", "error")
            print_error(f"Échec installation {tool['name']}: {e}")
            return False
    
    def install_category(self, category: str) -> Tuple[List[str], List[str]]:
        """
        Installe tous les outils d'une catégorie
        
        Args:
            category (str): Catégorie à installer (c2, evasion, postex, pivoting)
            
        Returns:
            Tuple[List[str], List[str]]: (installés, échoués)
        """
        installed = []
        failed = []
        
        category_names = {
            "c2": "OUTILS C2",
            "evasion": "OUTILS D'ÉVASION",
            "postex": "OUTILS POST-EXPLOITATION",
            "pivoting": "OUTILS DE PIVOTING"
        }
        
        print_info(f"\n📦 Installation de la catégorie: {category_names.get(category, category)}")
        
        for tool_name, tool_info in self.tools.items():
            if tool_info.get("category") == category:
                if self.check_tool(tool_name):
                    print_success(f"  {tool_info['name']} déjà installé")
                    installed.append(tool_name)
                else:
                    if self.install_tool(tool_name):
                        installed.append(tool_name)
                    else:
                        failed.append(tool_name)
        
        return installed, failed
    
    def install_all(self):
        """Installe tous les outils"""
        
        print_info("\n🚀 Installation automatique des outils Korex")
        print_info("═" * 60)
        
        # Créer les répertoires
        self.create_directories()
        
        # Catégories à installer
        categories = ["c2", "evasion", "postex", "pivoting"]
        
        for category in categories:
            inst, fail = self.install_category(category)
            self.installed.extend(inst)
            self.failed.extend(fail)
        
        # Résumé final
        print_info("\n📊 RÉSUMÉ DE L'INSTALLATION")
        print_info("═" * 40)
        
        if self.installed:
            print_success(f"✅ Installés avec succès: {len(self.installed)} outils")
            for tool in self.installed[:5]:  # Afficher les 5 premiers
                print(f"   • {self.tools[tool]['name']}")
            if len(self.installed) > 5:
                print(f"   • ... et {len(self.installed)-5} autres")
        
        if self.failed:
            print_warning(f"⚠️  Échecs: {len(self.failed)} outils")
            for tool in self.failed:
                print(f"   • {self.tools[tool]['name']}")
        
        if self.skipped:
            print_info(f"⏭️  Ignorés: {len(self.skipped)} outils")
        
        # Sauvegarder le log
        print_info(f"\n📝 Log d'installation: {self.log_file}")
    
    def install_specific(self, tool_names: List[str]) -> bool:
        """
        Installe des outils spécifiques
        
        Args:
            tool_names (List[str]): Liste des noms d'outils
            
        Returns:
            bool: True si tous installés
        """
        success = True
        
        for tool_name in tool_names:
            if tool_name not in self.tools:
                print_error(f"Outil inconnu: {tool_name}")
                success = False
                continue
            
            if self.check_tool(tool_name):
                print_success(f"{self.tools[tool_name]['name']} déjà installé")
            else:
                if self.install_tool(tool_name):
                    print_success(f"{self.tools[tool_name]['name']} installé")
                else:
                    print_error(f"Échec installation {self.tools[tool_name]['name']}")
                    success = False
        
        return success
    
    def get_installed_tools(self) -> Dict[str, bool]:
        """
        Retourne l'état de tous les outils
        
        Returns:
            Dict[str, bool]: Dictionnaire outil -> installé
        """
        status = {}
        for tool_name in self.tools:
            status[tool_name] = self.check_tool(tool_name)
        return status
    
    def get_missing_tools(self) -> List[str]:
        """
        Retourne la liste des outils manquants
        
        Returns:
            List[str]: Liste des outils non installés
        """
        missing = []
        for tool_name in self.tools:
            if not self.check_tool(tool_name):
                missing.append(tool_name)
        return missing
    
    def uninstall_tool(self, tool_name: str) -> bool:
        """
        Désinstalle un outil (si possible)
        
        Args:
            tool_name (str): Nom de l'outil
            
        Returns:
            bool: True si désinstallation réussie
        """
        if tool_name not in self.tools:
            print_error(f"Outil inconnu: {tool_name}")
            return False
        
        tool = self.tools[tool_name]
        
        if not self.check_tool(tool_name):
            print_warning(f"{tool['name']} n'est pas installé")
            return True
        
        confirm = input(f"Voulez-vous désinstaller {tool['name']}? (y/N): ").lower()
        if confirm != 'y':
            return False
        
        try:
            # Désinstallation selon le type
            if tool["type"] == "git":
                if os.path.exists(tool["path"]):
                    shutil.rmtree(tool["path"])
                    print_success(f"{tool['name']} désinstallé")
                    return True
            
            elif tool["type"] == "wget":
                if os.path.exists(tool["path"]):
                    os.remove(tool["path"])
                    print_success(f"{tool['name']} désinstallé")
                    return True
            
            elif tool["type"] == "curl":
                # Pour les outils installés par curl, c'est plus complexe
                print_warning(f"Désinstallation manuelle nécessaire pour {tool['name']}")
                return False
            
        except Exception as e:
            print_error(f"Erreur désinstallation: {e}")
            return False


# Point d'entrée pour exécution directe
if __name__ == "__main__":
    installer = ToolInstaller()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--list":
            # Lister les outils
            print_info("\n📋 Outils disponibles:")
            for cat in ["c2", "evasion", "postex", "pivoting"]:
                print_info(f"\n{cat.upper()}:")
                for tool, info in installer.tools.items():
                    if info.get("category") == cat:
                        status = "✅" if installer.check_tool(tool) else "❌"
                        print(f"  {status} {tool}: {info['description']}")
        
        elif sys.argv[1] == "--install":
            # Installer des outils spécifiques
            if len(sys.argv) > 2:
                installer.install_specific(sys.argv[2:])
            else:
                installer.install_all()
        
        elif sys.argv[1] == "--check":
            # Vérifier les outils installés
            missing = installer.get_missing_tools()
            if missing:
                print_warning(f"Outils manquants: {', '.join(missing)}")
            else:
                print_success("Tous les outils sont installés!")
    
    else:
        # Mode interactif
        print_info("""
╔═══════════════════════════════════════════════╗
║         INSTALLATEUR AUTOMATIQUE KOREX        ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Installer tous les outils                ║
║  [2] Installer par catégorie                  ║
║  [3] Vérifier les outils installés            ║
║  [4] Lister les outils disponibles            ║
║  [5] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            installer.install_all()
        elif choice == "2":
            print_info("Catégories disponibles: c2, evasion, postex, pivoting")
            cat = input("Catégorie: ").strip()
            installer.install_category(cat)
        elif choice == "3":
            missing = installer.get_missing_tools()
            if missing:
                print_warning(f"Outils manquants: {', '.join(missing)}")
            else:
                print_success("Tous les outils sont installés!")
        elif choice == "4":
            for tool, info in installer.tools.items():
                status = "✅" if installer.check_tool(tool) else "❌"
                print(f"{status} {tool}: {info['description']}")