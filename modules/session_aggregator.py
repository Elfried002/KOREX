#!/usr/bin/env python3
# Korex - Session Aggregator Module

import os
import sys
import time
import argparse
from typing import List, Dict, Any, Optional
from datetime import datetime

from utils.ascii_art import (
    show_module_banner,
    print_color,
    print_success,
    print_error,
    print_info,
    print_warning,
    print_table,
    clear_screen
)
from utils.helpers import ensure_dir, get_timestamp
from utils.subprocess_wrapper import safe_subprocess
from utils.logger import log
from core.config_manager import ConfigManager
from core.session import SessionManager

class SessionAggregator:
    """
    Agrégateur de sessions unifié
    Affiche et gère les sessions de tous les C2
    """
    
    def __init__(self):
        """Initialisation de l'agrégateur de sessions"""
        self.config = ConfigManager()
        self.session_manager = SessionManager()
        self.name = "Session Aggregator"
        self.description = "Vue unifiée de toutes les sessions"
        
        # Répertoire de loot
        self.loot_dir = ensure_dir(self.config.get('PATHS', 'loot_dir'))
        
        # Session en cours d'interaction
        self.current_session = None
    
    def run(self):
        """Point d'entrée principal en mode interactif"""
        clear_screen()
        show_module_banner('sessions')
        
        while True:
            # Mettre à jour les sessions
            self.session_manager.update_all()
            
            self.show_menu()
            choice = input("\nSessions > ").strip().lower()
            
            if choice in ['back', 'b', '0']:
                break
            elif choice in ['1', 'list']:
                self.list_sessions()
            elif choice in ['2', 'interact']:
                self.interact_with_session()
            elif choice in ['3', 'command']:
                self.run_command_on_session()
            elif choice in ['4', 'upload']:
                self.upload_file()
            elif choice in ['5', 'download']:
                self.download_file()
            elif choice in ['6', 'screenshot']:
                self.take_screenshot()
            elif choice in ['7', 'kill']:
                self.kill_session()
            elif choice in ['help', 'h']:
                self.show_help()
            else:
                print_error(f"Option invalide: {choice}")
    
    def show_menu(self):
        """Affiche le menu du module"""
        active_count = self.session_manager.get_active_count()
        
        print_color(f"""
     ═══════════════════════════════════════════════
                SESSION AGGREGATOR MENU             
     ═══════════════════════════════════════════════
       Sessions actives: {active_count}                              
     ═══════════════════════════════════════════════
                                                    
       [1] 📋 Lister les sessions                   
       [2] 💬 Interagir avec une session            
       [3] ⌨️ Exécuter une commande                 
       [4] 📤 Uploader un fichier                   
       [5] 📥 Downloader un fichier                 
       [6] 📸 Prendre un screenshot                 
       [7] ⚰️ Tuer une session                      
                                                    
       [0] 🔙 Retour                                 
       [help] ❓ Aide                                
                                                    
     ═══════════════════════════════════════════════
        """, "cyan")
    
    def list_sessions(self):
        """Liste toutes les sessions actives"""
        self.session_manager.display_sessions()
    
    def interact_with_session(self):
        """Interagit avec une session spécifique"""
        self.list_sessions()
        
        session_id = input("\nID de la session (ex: MSF-01): ").strip().upper()
        
        if not session_id:
            return
        
        print_info(f"Connexion à la session {session_id}...")
        print_warning("Tapez 'exit' pour revenir à Korex")
        
        self.session_manager.interact_with_session(session_id)
    
    def run_command_on_session(self):
        """Exécute une commande sur une session"""
        self.list_sessions()
        
        session_id = input("\nID de la session: ").strip().upper()
        command = input("Commande à exécuter: ").strip()
        
        if not session_id or not command:
            return
        
        print_info(f"Exécution de '{command}' sur {session_id}...")
        
        output = self.session_manager.interact_with_session(session_id, command)
        
        if output:
            print_color("\n📤 RÉSULTAT:", "green", True)
            print(output)
    
    def upload_file(self):
        """Upload un fichier vers la session"""
        self.list_sessions()
        
        session_id = input("\nID de la session: ").strip().upper()
        local_file = input("Fichier local à uploader: ").strip()
        remote_path = input("Chemin distant (défaut: C:\\Windows\\Temp\\): ").strip()
        
        if not os.path.exists(local_file):
            print_error("Fichier local non trouvé")
            return
        
        if not remote_path:
            remote_path = "C:\\Windows\\Temp\\"
        
        # Construire la commande d'upload selon le framework
        if session_id.startswith('MSF'):
            # Metasploit
            cmd = f"upload {local_file} {remote_path}"
        elif session_id.startswith('EMP'):
            # Empire
            cmd = f"upload {local_file} {remote_path}"
        else:
            print_error("Framework non supporté")
            return
        
        print_info(f"Upload de {local_file} vers {remote_path}...")
        
        # Exécuter
        self.session_manager.interact_with_session(session_id, cmd)
    
    def download_file(self):
        """Download un fichier depuis la session"""
        self.list_sessions()
        
        session_id = input("\nID de la session: ").strip().upper()
        remote_file = input("Fichier distant à downloader: ").strip()
        local_dir = input("Répertoire local [défaut: loot]: ").strip() or self.loot_dir
        
        timestamp = get_timestamp()
        local_file = os.path.join(local_dir, f"download_{timestamp}.bin")
        
        # Construire la commande de download
        if session_id.startswith('MSF'):
            cmd = f"download {remote_file} {local_file}"
        else:
            print_error("Framework non supporté")
            return
        
        print_info(f"Download de {remote_file} vers {local_file}...")
        
        # Exécuter
        self.session_manager.interact_with_session(session_id, cmd)
        
        if os.path.exists(local_file):
            print_success(f"Fichier sauvegardé: {local_file}")
    
    def take_screenshot(self):
        """Prend un screenshot de la session"""
        self.list_sessions()
        
        session_id = input("\nID de la session: ").strip().upper()
        
        timestamp = get_timestamp()
        screenshot_file = os.path.join(self.loot_dir, f"screenshot_{timestamp}.png")
        
        if session_id.startswith('MSF'):
            cmd = "screenshot"
        else:
            print_error("Framework non supporté")
            return
        
        print_info("Prise de screenshot en cours...")
        
        # Exécuter
        self.session_manager.interact_with_session(session_id, cmd)
        
        # Chercher le fichier screenshot généré
        time.sleep(2)  # Attendre que le screenshot soit sauvegardé
        
        # Chercher dans le répertoire Metasploit
        possible_paths = [
            f"/root/.msf4/loot/",
            f"/home/{os.getenv('USER')}/.msf4/loot/"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                files = os.listdir(path)
                screenshots = [f for f in files if f.endswith('.jpg') or f.endswith('.png')]
                if screenshots:
                    # Prendre le plus récent
                    latest = max(screenshots, key=lambda f: os.path.getctime(os.path.join(path, f)))
                    src = os.path.join(path, latest)
                    import shutil
                    shutil.copy2(src, screenshot_file)
                    print_success(f"Screenshot sauvegardé: {screenshot_file}")
                    return
        
        print_warning("Screenshot pris mais fichier non trouvé")
    
    def kill_session(self):
        """Tue une session"""
        self.list_sessions()
        
        session_id = input("\nID de la session à tuer: ").strip().upper()
        
        confirm = input(f"Tuer la session {session_id}? (y/N): ").lower()
        if confirm != 'y':
            return
        
        self.session_manager.kill_session(session_id)
        print_success(f"Session {session_id} tuée")
    
    def show_help(self):
        """Affiche l'aide du module"""
        print_color("""
    SESSION AGGREGATOR - AIDE
    ═══════════════════════════

    Commandes disponibles:
      list       → Lister toutes les sessions
      interact   → Mode interactif avec une session
      command    → Exécuter une commande unique
      upload     → Uploader un fichier
      download   → Downloader un fichier
      screenshot → Prendre un screenshot
      kill       → Tuer une session
      back       → Retour au menu principal
      help       → Cette aide

    Formats de session:
      • MSF-XX: Metasploit
      • EMP-XX: Empire
      • COV-XX: Covenant (à venir)

    Exemples:
      • Lister: list
      • Interagir: interact → MSF-01
      • Commande: command → MSF-01 → whoami
      • Screenshot: screenshot → MSF-01
        """, "yellow")
    
    def run_command_mode(self, args: List[str]):
        """
        Mode commande unique
        
        Args:
            args (List[str]): Arguments de la ligne de commande
        """
        parser = argparse.ArgumentParser(description='Agrégateur de sessions')
        parser.add_argument('--list', action='store_true', help='Lister les sessions')
        parser.add_argument('--interact', help='ID de session pour interagir')
        parser.add_argument('--command', help='Commande à exécuter')
        parser.add_argument('--upload', nargs=2, metavar=('LOCAL', 'REMOTE'), help='Uploader un fichier')
        parser.add_argument('--download', nargs=2, metavar=('REMOTE', 'LOCAL'), help='Downloader un fichier')
        parser.add_argument('--screenshot', help='ID de session pour screenshot')
        parser.add_argument('--kill', help='ID de session à tuer')
        
        try:
            parsed = parser.parse_args(args)
            
            if parsed.list:
                self.list_sessions()
            elif parsed.interact:
                self.session_manager.interact_with_session(parsed.interact)
            elif parsed.command and parsed.interact:
                self.session_manager.interact_with_session(parsed.interact, parsed.command)
            elif parsed.upload and parsed.interact:
                local, remote = parsed.upload
                if os.path.exists(local):
                    cmd = f"upload {local} {remote}"
                    self.session_manager.interact_with_session(parsed.interact, cmd)
                else:
                    print_error(f"Fichier {local} non trouvé")
            elif parsed.download and parsed.interact:
                remote, local = parsed.download
                cmd = f"download {remote} {local}"
                self.session_manager.interact_with_session(parsed.interact, cmd)
            elif parsed.screenshot:
                self.take_screenshot_for_session(parsed.screenshot)
            elif parsed.kill:
                self.session_manager.kill_session(parsed.kill)
        
        except SystemExit:
            pass
        except Exception as e:
            print_error(f"Erreur: {e}")
    
    def take_screenshot_for_session(self, session_id: str):
        """Prend un screenshot pour une session spécifique"""
        timestamp = get_timestamp()
        screenshot_file = os.path.join(self.loot_dir, f"screenshot_{timestamp}.png")
        
        cmd = "screenshot"
        self.session_manager.interact_with_session(session_id, cmd)
        
        print_success(f"Screenshot demandé pour {session_id}")


# Instance globale
_aggregator = None

def run():
    """Point d'entrée pour le module"""
    global _aggregator
    if _aggregator is None:
        _aggregator = SessionAggregator()
    _aggregator.run()

def run_command_mode(args):
    """Mode commande unique"""
    global _aggregator
    if _aggregator is None:
        _aggregator = SessionAggregator()
    _aggregator.run_command_mode(args)