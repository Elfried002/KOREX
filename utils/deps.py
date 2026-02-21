#!/usr/bin/env python3
# Korex - Dependency Checker
# Version 2.0 avec support des nouveaux outils

import os
import sys
import subprocess
import shutil
from typing import Dict, List, Tuple, Optional
from utils.ascii_art import print_color, print_success, print_error, print_warning, print_info

class DependencyChecker:
    """
    Vérifie que tous les outils nécessaires sont installés
    et accessibles dans le PATH
    """
    
    def __init__(self):
        """Initialise le checker avec la liste des dépendances"""
        # Outils requis (doivent être présents)
        self.required_tools = {
            'nmap': 'nmap',
            'msfvenom': 'metasploit-framework',
            'msfconsole': 'metasploit-framework',
            'python3': 'python3',
            'curl': 'curl',
            'wget': 'wget',
            'git': 'git'
        }
        
        # Outils optionnels (recommandés mais non bloquants)
        self.optional_tools = {
            # Reconnaissance
            'rustscan': 'rustscan',
            'masscan': 'masscan',
            
            # C2 Frameworks
            'empire': 'powershell-empire',
            'sliver': 'sliver',
            'sliver-client': 'sliver-client',
            
            # Obfuscation
            'upx': 'upx',
            'donut': 'donut',
            'veil': 'veil',
            'shellter': 'shellter',
            
            # Exploitation
            'hydra': 'hydra',
            'medusa': 'medusa',
            
            # Post-exploitation
            'mimikatz': 'mimikatz',
            'bloodhound': 'bloodhound',
            'neo4j': 'neo4j',
            
            # Compilation
            'mcs': 'mono-complete',
            'csc': 'mono-complete',
            
            # Outils personnalisés (dans /opt/korex-tools)
            'pezor': 'PEzor',
            'scarecrow': 'ScareCrow',
            'chisel': 'chisel',
            'ligolo': 'ligolo-ng',
            'sharphound': 'SharpHound',
            'rubeus': 'Rubeus',
            'seatbelt': 'Seatbelt'
        }
        
        self.missing_required = []
        self.missing_optional = []
        self.custom_tools_path = "/opt/korex-tools"
    
    def check_tool(self, tool_name: str) -> bool:
        """
        Vérifie si un outil est disponible
        
        Args:
            tool_name (str): Nom de l'outil à vérifier
            
        Returns:
            bool: True si l'outil est trouvé
        """
        # Vérifier d'abord dans le PATH
        if shutil.which(tool_name) is not None:
            return True
        
        # Vérifier dans le répertoire des outils personnalisés
        custom_paths = {
            'pezor': f"{self.custom_tools_path}/PEzor/PEzor.sh",
            'scarecrow': f"{self.custom_tools_path}/ScareCrow/ScareCrow",
            'chisel': "/usr/local/bin/chisel",
            'ligolo': f"{self.custom_tools_path}/ligolo-ng/agent",
            'sharphound': f"{self.custom_tools_path}/SharpHound/SharpHound.exe",
            'rubeus': f"{self.custom_tools_path}/Rubeus/Rubeus.exe",
            'seatbelt': f"{self.custom_tools_path}/Seatbelt/Seatbelt.exe"
        }
        
        if tool_name in custom_paths:
            return os.path.exists(custom_paths[tool_name])
        
        return False
    
    def check_all(self) -> Tuple[bool, List[str], List[str]]:
        """
        Vérifie toutes les dépendances
        
        Returns:
            Tuple[bool, List[str], List[str]]: 
                - True si toutes les dépendances requises sont satisfaites
                - Liste des outils requis manquants
                - Liste des outils optionnels manquants
        """
        self.missing_required = []
        self.missing_optional = []
        
        # Vérifier les outils requis
        for tool, package in self.required_tools.items():
            if not self.check_tool(tool):
                self.missing_required.append((tool, package))
        
        # Vérifier les outils optionnels
        for tool, package in self.optional_tools.items():
            if not self.check_tool(tool):
                self.missing_optional.append((tool, package))
        
        return (len(self.missing_required) == 0, self.missing_required, self.missing_optional)
    
    def display_report(self):
        """Affiche un rapport détaillé des dépendances"""
        print_info("Vérification des dépendances Korex v2.0...\n")
        
        # Afficher les outils requis
        print_color("📦 OUTILS REQUIS:", "cyan", True)
        for tool, package in self.required_tools.items():
            if self.check_tool(tool):
                print_success(f"{tool:15} → trouvé")
            else:
                print_error(f"{tool:15} → manquant (sudo apt install {package})")
        
        print()  # Ligne vide
        
        # Afficher les outils optionnels
        print_color("🔧 OUTILS OPTIONNELS:", "yellow", True)
        
        # Regrouper par catégorie
        categories = {
            'recon': ['rustscan', 'masscan'],
            'c2': ['empire', 'sliver', 'sliver-client'],
            'obfuscation': ['upx', 'donut', 'veil', 'shellter'],
            'exploit': ['hydra', 'medusa'],
            'postex': ['mimikatz', 'bloodhound', 'neo4j'],
            'compilation': ['mcs', 'csc'],
            'custom': ['pezor', 'scarecrow', 'chisel', 'ligolo', 'sharphound', 'rubeus', 'seatbelt']
        }
        
        for category, tools in categories.items():
            print_color(f"\n  {category.upper()}:", "blue")
            for tool in tools:
                if tool in self.optional_tools:
                    package = self.optional_tools[tool]
                    if self.check_tool(tool):
                        print_success(f"    {tool:15} → trouvé")
                    else:
                        print_warning(f"    {tool:15} → manquant")
        
        print()  # Ligne vide
        
        # Afficher les recommandations pour les RATs
        print_color("🐀 RECOMMANDATIONS POUR RATS:", "green", True)
        if not self.check_tool('mcs'):
            print_warning("  mono-complete → requis pour compiler les RATs C#")
            print("    sudo apt install mono-complete")
        else:
            print_success("  mono-complete → installé (compilation RATs possible)")
        
        # Vérifier les outils personnalisés
        print_color("\n🔧 OUTILS PERSONNALISÉS (/opt/korex-tools):", "cyan", True)
        if os.path.exists(self.custom_tools_path):
            tools_found = os.listdir(self.custom_tools_path)
            for tool in ['PEzor', 'ScareCrow', 'ligolo-ng', 'SharpHound', 'Rubeus', 'Seatbelt']:
                if any(tool.lower() in t.lower() for t in tools_found):
                    print_success(f"  {tool:15} → présent")
                else:
                    print_warning(f"  {tool:15} → absent")
        else:
            print_warning(f"  Répertoire {self.custom_tools_path} non trouvé")
        
        print()  # Ligne vide
        
        # Résumé
        if not self.missing_required:
            print_success("✅ Tous les outils requis sont installés")
        else:
            print_error(f"❌ {len(self.missing_required)} outil(s) requis manquant(s)")
        
        if self.missing_optional:
            print_warning(f"⚠️  {len(self.missing_optional)} outil(s) optionnel(s) manquant(s)")
    
    def install_missing(self, auto_confirm: bool = False) -> bool:
        """
        Tente d'installer les dépendances manquantes
        
        Args:
            auto_confirm (bool): Si True, ne demande pas confirmation
            
        Returns:
            bool: True si l'installation a réussi
        """
        if not self.missing_required and not self.missing_optional:
            print_success("Toutes les dépendances sont déjà installées")
            return True
        
        # Lister les paquets à installer
        packages = []
        for _, package in self.missing_required:
            packages.append(package)
        for _, package in self.missing_optional:
            packages.append(package)
        
        packages = list(set(packages))  # Supprimer les doublons
        
        # Ajouter mono-complete si nécessaire pour les RATs
        if not self.check_tool('mcs'):
            packages.append('mono-complete')
        
        print_warning(f"Paquets à installer: {', '.join(packages)}")
        
        if not auto_confirm:
            confirm = input("Voulez-vous installer ces paquets ? (y/N): ").lower()
            if confirm != 'y':
                print_info("Installation annulée")
                return False
        
        try:
            print_info("Mise à jour des dépôts...")
            subprocess.run(['sudo', 'apt', 'update'], check=True)
            
            print_info("Installation des paquets...")
            subprocess.run(['sudo', 'apt', 'install', '-y'] + packages, check=True)
            
            print_success("Installation terminée avec succès")
            return True
            
        except subprocess.CalledProcessError as e:
            print_error(f"Erreur lors de l'installation: {e}")
            return False
        except Exception as e:
            print_error(f"Erreur inattendue: {e}")
            return False
    
    def get_tool_path(self, tool_name: str) -> Optional[str]:
        """
        Retourne le chemin complet d'un outil
        
        Args:
            tool_name (str): Nom de l'outil
            
        Returns:
            Optional[str]: Chemin complet ou None si non trouvé
        """
        # Chercher dans le PATH
        path = shutil.which(tool_name)
        if path:
            return path
        
        # Chercher dans les chemins personnalisés
        custom_paths = {
            'pezor': f"{self.custom_tools_path}/PEzor/PEzor.sh",
            'scarecrow': f"{self.custom_tools_path}/ScareCrow/ScareCrow",
            'chisel': "/usr/local/bin/chisel",
            'ligolo-agent': f"{self.custom_tools_path}/ligolo-ng/agent",
            'ligolo-proxy': f"{self.custom_tools_path}/ligolo-ng/proxy",
            'sharphound': f"{self.custom_tools_path}/SharpHound/SharpHound.exe",
            'rubeus': f"{self.custom_tools_path}/Rubeus/Rubeus.exe",
            'seatbelt': f"{self.custom_tools_path}/Seatbelt/Seatbelt.exe"
        }
        
        if tool_name in custom_paths and os.path.exists(custom_paths[tool_name]):
            return custom_paths[tool_name]
        
        return None


# Fonction de convenance pour vérification rapide
def check_dependencies():
    """Fonction rapide pour vérifier les dépendances"""
    checker = DependencyChecker()
    success, missing_req, missing_opt = checker.check_all()
    checker.display_report()
    return success


# Si exécuté directement
if __name__ == "__main__":
    check_dependencies()