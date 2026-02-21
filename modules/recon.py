#!/usr/bin/env python3
# Korex - Reconnaissance Module

import os
import sys
import time
import argparse
import subprocess
from datetime import datetime
from typing import List, Dict, Any, Optional

from utils.ascii_art import (
    show_module_banner,
    print_color,
    print_success,
    print_error,
    print_info,
    print_warning,
    clear_screen
)
from utils.helpers import (
    validate_ip_range,
    ensure_dir,
    get_timestamp,
    parse_nmap_output
)
from utils.subprocess_wrapper import safe_subprocess, run_command
from utils.logger import log
from core.config_manager import ConfigManager

class ReconModule:
    """
    Module de reconnaissance réseau
    Utilise Nmap, Rustscan, Masscan pour scanner les réseaux
    """
    
    def __init__(self):
        """Initialisation du module de reconnaissance"""
        self.config = ConfigManager()
        self.name = "Reconnaissance"
        self.description = "Scan réseau avec Nmap, Rustscan, Masscan"
        
        # Répertoire de sortie
        self.output_dir = ensure_dir(self.config.get('PATHS', 'report_dir') + '/recon')
        self.current_scan = None
        
        # Scanners disponibles
        self.scanners = {
            'nmap': self.scan_nmap,
            'rustscan': self.scan_rustscan,
            'masscan': self.scan_masscan
        }
    
    def run(self):
        """Point d'entrée principal en mode interactif"""
        clear_screen()
        show_module_banner('recon')
        
        while True:
            self.show_menu()
            choice = input("\nRecon > ").strip().lower()
            
            if choice in ['back', 'b', '0']:
                break
            elif choice in ['1', 'nmap']:
                self.interactive_scan('nmap')
            elif choice in ['2', 'rustscan']:
                self.interactive_scan('rustscan')
            elif choice in ['3', 'masscan']:
                self.interactive_scan('masscan')
            elif choice in ['4', 'results']:
                self.show_results()
            elif choice in ['5', 'export']:
                self.export_results()
            elif choice in ['help', 'h']:
                self.show_help()
            else:
                print_error(f"Option invalide: {choice}")
    
    def show_menu(self):
        """Affiche le menu du module"""
        print_color("""
     ═══════════════════════════════════════════════
                   RECONNAISSANCE MENU              
     ═══════════════════════════════════════════════
                                                    
       [1] 🔍 Nmap scan                             
       [2] ⚡ Rustscan (rapide)                      
       [3] 🌐 Massscan (massif)                      
       [4] 📊 Voir les résultats                     
       [5] 💾 Exporter les résultats                  
                                                    
       [0] 🔙 Retour                                 
       [help] ❓ Aide                                
                                                    
     ═══════════════════════════════════════════════
        """, "cyan")
    
    def interactive_scan(self, scanner: str):
        """
        Lance un scan interactif
        
        Args:
            scanner (str): Type de scanner à utiliser
        """
        print_info(f"Scan avec {scanner.upper()}")
        
        # Demander la cible
        target = input("Cible (IP, range, domaine): ").strip()
        if not target:
            print_error("Cible requise")
            return
        
        # Valider la cible
        if not validate_ip_range(target) and not '.' in target:
            print_warning("Format de cible non standard, continuation quand même...")
        
        # Demander les ports
        ports = input("Ports (défaut: top 1000): ").strip()
        if not ports:
            ports = self.config.get('RECON', 'quick_ports', '21,22,23,80,443,8080')
        
        # Options supplémentaires
        print_info("Options supplémentaires:")
        print("  [1] Détection OS")
        print("  [2] Détection versions")
        print("  [3] Scripts NSE (par défaut)")
        print("  [4] Aucune")
        
        opt_choice = input("Choix (défaut: 3): ").strip() or "3"
        
        options = ""
        if opt_choice == "1":
            options = "-O"
        elif opt_choice == "2":
            options = "-sV"
        elif opt_choice == "3":
            options = "-sC -sV"
        
        # Lancer le scan
        print_info(f"Lancement du scan {scanner} sur {target}...")
        
        if scanner == 'nmap':
            self.scan_nmap(target, ports, options)
        elif scanner == 'rustscan':
            self.scan_rustscan(target, ports)
        elif scanner == 'masscan':
            self.scan_masscan(target, ports)
    
    def scan_nmap(self, target: str, ports: str = None, options: str = "-sC -sV"):
        """
        Lance un scan Nmap
        
        Args:
            target (str): Cible à scanner
            ports (str): Ports à scanner
            options (str): Options Nmap supplémentaires
        """
        timestamp = get_timestamp()
        output_file = f"{self.output_dir}/nmap_{timestamp}"
        
        # Construire la commande
        cmd = ["nmap"]
        
        if ports:
            cmd.extend(["-p", ports])
        
        if options:
            cmd.extend(options.split())
        
        cmd.extend(["-oA", output_file, target])
        
        print_info(f"Commande: {' '.join(cmd)}")
        print_info("Scan en cours... (peut prendre du temps)")
        
        try:
            # Exécuter le scan
            result = safe_subprocess(cmd, timeout=None, capture_output=True)
            
            if result.returncode == 0:
                print_success(f"Scan terminé! Résultats sauvegardés dans {output_file}")
                
                # Afficher un résumé
                self.show_nmap_summary(output_file + ".nmap")
                
                self.current_scan = {
                    'scanner': 'nmap',
                    'target': target,
                    'timestamp': timestamp,
                    'output': output_file
                }
            else:
                print_error(f"Erreur lors du scan: {result.stderr}")
        
        except Exception as e:
            print_error(f"Erreur: {e}")
    
    def scan_rustscan(self, target: str, ports: str = None):
        """
        Lance un scan Rustscan (rapide)
        
        Args:
            target (str): Cible à scanner
            ports (str): Ports à scanner
        """
        timestamp = get_timestamp()
        output_file = f"{self.output_dir}/rustscan_{timestamp}"
        
        # Construire la commande
        cmd = ["rustscan", "-a", target, "--range"]
        
        if ports:
            cmd.append(ports)
        else:
            cmd.append("1-1000")
        
        cmd.extend(["--", "-oN", f"{output_file}.txt"])
        
        print_info(f"Commande: {' '.join(cmd)}")
        print_info("Scan Rustscan en cours... (rapide)")
        
        try:
            result = safe_subprocess(cmd, timeout=None, capture_output=True)
            
            if result.returncode == 0:
                print_success(f"Scan terminé! Résultats dans {output_file}.txt")
                
                # Afficher les ports ouverts
                self.show_rustscan_summary(result.stdout)
                
                self.current_scan = {
                    'scanner': 'rustscan',
                    'target': target,
                    'timestamp': timestamp,
                    'output': output_file
                }
            else:
                print_error(f"Erreur Rustscan: {result.stderr}")
        
        except Exception as e:
            print_error(f"Erreur: {e}")
    
    def scan_masscan(self, target: str, ports: str = None):
        """
        Lance un scan Masscan (massif)
        
        Args:
            target (str): Cible à scanner
            ports (str): Ports à scanner
        """
        timestamp = get_timestamp()
        output_file = f"{self.output_dir}/masscan_{timestamp}"
        
        # Demander le débit
        rate = input("Débit (paquets/sec, défaut: 1000): ").strip() or "1000"
        
        # Construire la commande
        cmd = [
            "masscan",
            "-p", ports if ports else "1-65535",
            "--rate", rate,
            "-oG", f"{output_file}.gnmap",
            target
        ]
        
        print_info(f"Commande: {' '.join(cmd)}")
        print_warning("Masscan peut être très agressif! Utilisez avec précaution.")
        
        confirm = input("Continuer? (y/N): ").lower()
        if confirm != 'y':
            print_info("Scan annulé")
            return
        
        try:
            result = safe_subprocess(cmd, timeout=None, capture_output=True)
            
            if result.returncode == 0:
                print_success(f"Scan terminé! Résultats dans {output_file}.gnmap")
                self.current_scan = {
                    'scanner': 'masscan',
                    'target': target,
                    'timestamp': timestamp,
                    'output': output_file
                }
            else:
                print_error(f"Erreur Masscan: {result.stderr}")
        
        except Exception as e:
            print_error(f"Erreur: {e}")
    
    def show_nmap_summary(self, filepath: str):
        """Affiche un résumé du scan Nmap"""
        try:
            if not os.path.exists(filepath):
                return
            
            with open(filepath, 'r') as f:
                content = f.read()
            
            # Extraire les hôtes
            import re
            hosts = re.findall(r'Nmap scan report for ([\d\.]+)', content)
            
            print_color(f"\n📊 RÉSUMÉ DU SCAN:", "yellow", True)
            print(f"  Hôtes trouvés: {len(hosts)}")
            
            for host in hosts[:5]:  # Limiter à 5
                print(f"  • {host}")
            
            if len(hosts) > 5:
                print(f"  ... et {len(hosts) - 5} autres")
        
        except Exception as e:
            pass
    
    def show_rustscan_summary(self, output: str):
        """Affiche un résumé du scan Rustscan"""
        print_color(f"\n📊 RÉSULTATS RUSTSCAN:", "yellow", True)
        
        # Extraire les ports ouverts
        import re
        ports = re.findall(r'Open (\d+\.\d+\.\d+\.\d+):(\d+)', output)
        
        if ports:
            for ip, port in ports[:10]:
                print(f"  • {ip}:{port} ouvert")
        else:
            print("  Aucun port ouvert détecté")
    
    def show_results(self):
        """Affiche les résultats des scans précédents"""
        print_info("Scans sauvegardés:")
        
        # Lister les fichiers de scan
        scans = []
        for f in os.listdir(self.output_dir):
            if f.endswith('.nmap') or f.endswith('.gnmap') or f.endswith('.txt'):
                scans.append(f)
        
        if not scans:
            print_warning("Aucun scan trouvé")
            return
        
        for i, scan in enumerate(sorted(scans, reverse=True)[:10], 1):
            size = os.path.getsize(os.path.join(self.output_dir, scan))
            print(f"  [{i}] {scan} ({size} bytes)")
        
        choice = input("\nVoir le détail d'un scan (numéro ou 0 pour quitter): ").strip()
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(scans):
                filepath = os.path.join(self.output_dir, scans[idx])
                with open(filepath, 'r') as f:
                    content = f.read()
                print_color(f"\n{scans[idx]}:", "cyan", True)
                print(content[:1000])  # Afficher les 1000 premiers caractères
                if len(content) > 1000:
                    print("... (tronqué)")
        except:
            pass
    
    def export_results(self):
        """Exporte les résultats dans différents formats"""
        print_info("Export des résultats")
        print("  [1] CSV")
        print("  [2] JSON")
        print("  [3] HTML")
        
        choice = input("Format (défaut: JSON): ").strip() or "2"
        
        # À implémenter selon les besoins
        print_info("Fonctionnalité à venir...")
    
    def show_help(self):
        """Affiche l'aide du module"""
        print_color("""
    RECONNAISSANCE - AIDE
    ═════════════════════

    Commandes disponibles:
      nmap      → Lance un scan Nmap
      rustscan  → Scan rapide avec Rustscan
      masscan   → Scan massif avec Masscan
      results   → Voir les scans précédents
      export    → Exporter les résultats
      back      → Retour au menu principal
      help      → Cette aide

    Exemples:
      • Scan rapide: rustscan -a 192.168.1.1
      • Scan complet: nmap -p- -sV 192.168.1.1
      • Scan réseau: nmap -sP 192.168.1.0/24
        """, "yellow")
    
    def run_command_mode(self, args: List[str]):
        """
        Mode commande unique
        
        Args:
            args (List[str]): Arguments de la ligne de commande
        """
        parser = argparse.ArgumentParser(description='Module de reconnaissance')
        parser.add_argument('--target', required=True, help='Cible à scanner')
        parser.add_argument('--ports', help='Ports à scanner')
        parser.add_argument('--quick', action='store_true', help='Scan rapide')
        parser.add_argument('--full', action='store_true', help='Scan complet')
        parser.add_argument('--os-detection', action='store_true', help='Détection OS')
        parser.add_argument('--output', help='Fichier de sortie')
        
        try:
            parsed = parser.parse_args(args)
            
            # Déterminer les options
            options = ""
            if parsed.quick:
                ports = parsed.ports or self.config.get('RECON', 'quick_ports')
                self.scan_nmap(parsed.target, ports, "-F")
            elif parsed.full:
                self.scan_nmap(parsed.target, "1-65535", "-sV")
            elif parsed.os_detection:
                self.scan_nmap(parsed.target, parsed.ports, "-O")
            else:
                self.scan_nmap(parsed.target, parsed.ports, "-sC -sV")
        
        except SystemExit:
            # Éviter de quitter le programme
            pass
        except Exception as e:
            print_error(f"Erreur: {e}")


# Instance globale
_recon = None

def run():
    """Point d'entrée pour le module"""
    global _recon
    if _recon is None:
        _recon = ReconModule()
    _recon.run()

def run_command_mode(args):
    """Mode commande unique"""
    global _recon
    if _recon is None:
        _recon = ReconModule()
    _recon.run_command_mode(args)