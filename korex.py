#!/usr/bin/env python3
# Korex Framework v2.0
# Point d'entrée principal avec support des nouvelles fonctionnalités

import os
import sys
import argparse
import signal
import configparser

# Version
__version__ = "2.0"

def get_data_path():
    """Récupère le chemin des données depuis la config"""
    config = configparser.ConfigParser()
    
    # Essayer config utilisateur d'abord
    user_config = os.path.expanduser("~/.korex/config.conf")
    if os.path.exists(user_config):
        config.read(user_config)
        if 'GENERAL' in config and 'DATA_DIR' in config['GENERAL']:
            return config['GENERAL']['DATA_DIR']
    
    # Sinon config globale
    global_config = "/etc/korex/korex.conf"
    if os.path.exists(global_config):
        config.read(global_config)
        if 'GENERAL' in config and 'DATA_DIR' in config['GENERAL']:
            return config['GENERAL']['DATA_DIR']
    
    # Fallback
    return "/home/user/korex_data"

# Récupérer les chemins
KOREX_PATH = os.environ.get('KOREX_PATH', '/usr/share/korex')
KOREX_DATA = os.environ.get('KOREX_DATA', get_data_path())
KOREX_TOOLS = os.environ.get('KOREX_TOOLS', '/opt/korex-tools')

# Ajouter les chemins au PYTHONPATH
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

def signal_handler(sig, frame):
    """Gestionnaire de signal pour Ctrl+C"""
    try:
        from utils.ascii_art import print_color
        print_color("\n\n[!] Interruption utilisateur. Au revoir !", "yellow")
    except:
        print("\n\n[!] Interruption utilisateur. Au revoir !")
    sys.exit(0)

def main():
    """Point d'entrée principal de Korex v2.0"""
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Vérifier que le système est compatible
    if not (os.path.exists('/etc/kali-release') or 
            os.path.exists('/etc/parrot-release') or
            'kali' in os.uname().version.lower() or
            'parrot' in os.uname().version.lower()):
        print("\n[!] Attention: Korex est conçu pour Kali Linux et Parrot Security OS")
        print("[!] Certaines fonctionnalités peuvent ne pas fonctionner correctement\n")
    
    try:
        from utils.ascii_art import show_main_banner, print_error, print_success, print_info
        from core.menu import InteractiveMenu
        from core.command_mode import CommandMode
        from core.help_system import HelpSystem
        from utils.deps import DependencyChecker
    except ImportError as e:
        print(f"\n[!] Erreur d'importation: {e}")
        print(f"[+] Chemin d'installation: {KOREX_PATH}")
        print("[+] Vérifiez que Korex est correctement installé")
        print("[+] Commande: sudo ./install.sh")
        sys.exit(1)
    
    parser = argparse.ArgumentParser(
        description='Korex Framework v2.0 - Advanced Security Operations Framework',
        usage='korex [options] [commande]',
        add_help=False
    )
    
    parser.add_argument('commande', nargs='?', help='Commande unique (mode non-interactif)')
    parser.add_argument('--help', '-h', action='store_true', help='Affiche cette aide')
    parser.add_argument('--version', '-v', action='version', version=f'Korex v{__version__}')
    parser.add_argument('--check-deps', action='store_true', help='Vérifie les dépendances installées')
    parser.add_argument('--paths', action='store_true', help='Affiche les chemins d\'installation')
    parser.add_argument('--update', action='store_true', help='Vérifie les mises à jour')
    parser.add_argument('--info', action='store_true', help='Affiche les informations système')
    
    args, unknown = parser.parse_known_args()
    
    # Afficher la bannière
    show_main_banner()
    
    if args.paths:
        print(f"\n[+] Chemins Korex v{__version__}:")
        print(f"    Installation: {KOREX_PATH}")
        print(f"    Données:      {KOREX_DATA}")
        print(f"    Outils:       {KOREX_TOOLS}")
        print(f"    Config:       /etc/korex/korex.conf")
        print(f"    Config user:  ~/.korex/config.conf\n")
        sys.exit(0)
    
    if args.info:
        from utils.helpers import get_system_info
        info = get_system_info()
        print(f"\n[+] Informations système:")
        for key, value in info.items():
            print(f"    {key}: {value}")
        print(f"    korex_version: {__version__}")
        print()
        sys.exit(0)
    
    if args.update:
        try:
            from installers.update_checker import UpdateChecker
            checker = UpdateChecker()
            if checker.check_for_updates(force=True):
                print_info("\n📦 Une mise à jour est disponible!")
                checker.display_update_info()
                response = input("\nVoulez-vous mettre à jour maintenant? (y/N): ").lower()
                if response == 'y':
                    checker.perform_update()
            else:
                print_success("Korex est à jour!")
        except ImportError:
            print_error("Module de mise à jour non disponible")
        sys.exit(0)
    
    if args.help:
        help_system = HelpSystem()
        help_system.show_command_mode_help()
        sys.exit(0)
    
    if args.check_deps:
        checker = DependencyChecker()
        checker.check_all()
        sys.exit(0)
    
    # Mode commande unique (si une commande est fournie)
    if args.commande:
        # Reconstruire la ligne de commande avec les arguments inconnus
        full_command = args.commande
        if unknown:
            full_command += " " + " ".join(unknown)
        
        cmd = CommandMode()
        cmd.execute(full_command)
    
    # Mode interactif (par défaut)
    else:
        # Vérification rapide
        checker = DependencyChecker()
        success, missing_req, _ = checker.check_all()
        
        if not success:
            print_error("\n[!] Dépendances critiques manquantes!")
            checker.display_report()
            confirm = input("\nContinuer quand même? (y/N): ").lower()
            if confirm != 'y':
                sys.exit(1)
        
        # Vérifier les mises à jour en arrière-plan
        try:
            from installers.update_checker import UpdateChecker
            checker = UpdateChecker()
            if checker.check_for_updates():
                print_info("\n📦 Une mise à jour est disponible! Tapez 'korex --update' pour mettre à jour.")
        except:
            pass
        
        # Lancer le menu interactif
        menu = InteractiveMenu()
        try:
            menu.run()
        except KeyboardInterrupt:
            from utils.ascii_art import print_color
            print_color("\n\n[+] Au revoir !", "green")
            sys.exit(0)

if __name__ == "__main__":
    main()