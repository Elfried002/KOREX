#!/usr/bin/env python3
# Korex - Interactive Menu System
# Version 2.0 avec support des nouvelles intégrations

import os
import sys
import time
from utils.ascii_art import (
    show_main_banner,
    show_menu_header,
    clear_screen,
    print_color
)
from core.help_system import HelpSystem
from core.config_manager import ConfigManager
from core.session import SessionManager
from utils.logger import log

class InteractiveMenu:
    """
    Gestionnaire du menu interactif de Korex
    Mode par défaut du framework
    """
    
    def __init__(self):
        """Initialisation du menu"""
        self.running = True
        self.current_module = None
        self.help = HelpSystem()
        self.config = ConfigManager()
        self.sessions = SessionManager()
        self.user = os.getenv('USER', 'unknown')
        
        # Vérifier les privilèges
        if os.geteuid() != 0:
            print_color("[!] Korex devrait être lancé avec sudo pour toutes les fonctionnalités", "yellow")
            time.sleep(2)
    
    def run(self):
        """Boucle principale du menu"""
        while self.running:
            self.show_main_menu()
            choice = input("\n\033[96mKorex > \033[0m").strip().lower()
            self.process_choice(choice)
    
    def show_main_menu(self):
        """Affiche le menu principal avec ASCII art"""
        clear_screen()
        show_main_banner()
        
        print_color("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                   KOREX v2.0 - MAIN MENU                  ║
    ╠═══════════════════════════════════════════════════════════╣
    ║                                                           ║
    ║ ┌─── MODULES PRINCIPAUX ────┐ ┌───── INTÉGRATIONS ──────┐ ║
    ║ │                           │ │                         │ ║
    ║ │ [01] RECONNAISSANCE       │ │ [11] SLIVER C2          │ ║
    ║ │ [02] PAYLOAD FACTORY      │ │ [12] MYTHIC C2          │ ║
    ║ │ [03] RATS TRADITIONNELS   │ │ [13] COVENANT C2        │ ║
    ║ │ [04] RATS C2 MODERNES     │ │ [14] OUTILS ÉVASION     │ ║
    ║ │ [05] RATS FILELESS        │ │ [15] PIVOTING           │ ║
    ║ │ [06] C2 CONTROLLER        │ │ [16] POST-EX AVANCÉ     │ ║
    ║ │ [07] SESSION AGGREGATOR   │ │ [17] OPSEC              │ ║
    ║ │ [08] EXPLOITATION         │ │                         │ ║
    ║ │ [09] POST-EXPLOITATION    │ └─────────────────────────┘ ║
    ║ │ [10] REPORT ENGINE        │                             ║
    ║ │                           │     ┌──────────────────┐    ║
    ║ └───────────────────────────┘     │ [98] HELP        │    ║
    ║                                   │ [99] EXIT        │    ║
    ║                                   └──────────────────┘    ║
    ╚═══════════════════════════════════════════════════════════╝
        """, "cyan")
        
        # Afficher le nombre de sessions actives si disponibles
        active_count = self.sessions.get_active_count()
        if active_count > 0:
            print_color(f"    [!] {active_count} session(s) active(s) - Tapez '07' pour voir", "green")
    
    def process_choice(self, choice):
        """Traite le choix de l'utilisateur"""
        
        # Commandes spéciales
        if choice in ['cls', 'clear']:
            clear_screen()
            return
            
        if choice in ['98', 'help', 'h', '?']:
            self.help.show_interactive_help()
            input("\nAppuyez sur Entrée pour continuer...")
            return
            
        if choice in ['99', 'exit', 'quit', 'q']:
            self.exit_framework()
            return
        
        # Navigation vers les modules
        modules = {
            # Modules principaux
            '01': {'name': 'recon', 'handler': self.launch_recon},
            '02': {'name': 'payload', 'handler': self.launch_payload},
            '03': {'name': 'traditional', 'handler': self.launch_traditional_rat},
            '04': {'name': 'modern', 'handler': self.launch_modern_rat},
            '05': {'name': 'fileless', 'handler': self.launch_fileless_rat},
            '06': {'name': 'c2', 'handler': self.launch_c2},
            '07': {'name': 'sessions', 'handler': self.launch_sessions},
            '08': {'name': 'exploit', 'handler': self.launch_exploit},
            '09': {'name': 'postex', 'handler': self.launch_postex},
            '10': {'name': 'report', 'handler': self.launch_report},
            
            # Nouvelles intégrations
            '11': {'name': 'sliver', 'handler': self.launch_sliver},
            '12': {'name': 'mythic', 'handler': self.launch_mythic},
            '13': {'name': 'covenant', 'handler': self.launch_covenant},
            '14': {'name': 'evasion', 'handler': self.launch_evasion},
            '15': {'name': 'pivoting', 'handler': self.launch_pivoting},
            '16': {'name': 'postex-adv', 'handler': self.launch_postex_advanced},
            '17': {'name': 'opsec', 'handler': self.launch_opsec}
        }
        
        # Vérifier si le choix correspond à un numéro
        if choice in modules:
            modules[choice]['handler']()
            return
            
        # Vérifier si le choix correspond à un nom de module
        for key, module in modules.items():
            if choice == module['name']:
                module['handler']()
                return
        
        # Si on arrive ici, choix invalide
        print_color(f"\n[!] Option invalide : '{choice}'", "red")
        print_color("[?] Tapez '98' ou 'help' pour voir la documentation", "yellow")
        time.sleep(2)
    
    # ======= Modules existants =======
    
    def launch_recon(self):
        """Lance le module de reconnaissance"""
        print_color("\n[+] Chargement du module Reconnaissance...", "blue")
        from modules import recon
        recon.run()
    
    def launch_payload(self):
        """Lance le module de génération de payloads générique"""
        print_color("\n[+] Chargement du module Payload Factory...", "blue")
        from modules import payload_factory
        payload_factory.run()
    
    def launch_traditional_rat(self):
        """Lance le module RATs traditionnels"""
        print_color("\n[+] Chargement du module RATs Traditionnels...", "green")
        from modules.rats import traditional_rat
        traditional_rat.run()
    
    def launch_modern_rat(self):
        """Lance le module RATs C2 modernes"""
        print_color("\n[+] Chargement du module RATs C2 Modernes...", "red")
        from modules.rats import modern_c2_rat
        modern_c2_rat.run()
    
    def launch_fileless_rat(self):
        """Lance le module RATs fileless"""
        print_color("\n[+] Chargement du module RATs Fileless...", "magenta")
        from modules.rats import fileless_rat
        fileless_rat.run()
    
    def launch_c2(self):
        """Lance le module C2 Controller"""
        print_color("\n[+] Chargement du module C2 Controller...", "yellow")
        from modules import c2_controller
        c2_controller.run()
    
    def launch_sessions(self):
        """Lance le module Session Aggregator"""
        print_color("\n[+] Chargement du module Session Aggregator...", "cyan")
        from modules import session_aggregator
        session_aggregator.run()
    
    def launch_exploit(self):
        """Lance le module d'exploitation"""
        print_color("\n[+] Chargement du module Exploitation...", "red")
        from modules import exploitation
        exploitation.run()
    
    def launch_postex(self):
        """Lance le module de post-exploitation"""
        print_color("\n[+] Chargement du module Post-Exploitation...", "magenta")
        from modules import postex
        postex.run()
    
    def launch_report(self):
        """Lance le module de génération de rapports"""
        print_color("\n[+] Chargement du module Report Engine...", "blue")
        from modules import report_engine
        report_engine.run()
    
    # ======= NOUVELLES INTÉGRATIONS =======
    
    def launch_sliver(self):
        """Lance l'intégration Sliver C2"""
        print_color("\n[+] Chargement de l'intégration Sliver C2...", "yellow")
        try:
            from integrations.c2_frameworks.sliver_api import SliverAPI
            sliver = SliverAPI()
            # Afficher un menu simple
            self._show_sliver_menu(sliver)
        except ImportError as e:
            print_color(f"[!] Module Sliver non disponible: {e}", "red")
            print_color("[!] Installez-le avec: python3 /usr/share/korex/installers/tool_installer.py --install sliver", "yellow")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _show_sliver_menu(self, sliver):
        """Affiche le menu Sliver"""
        while True:
            clear_screen()
            print_color("""
    ╔═══════════════════════════════════════════════╗
    ║               SLIVER C2 MENU                  ║
    ╠═══════════════════════════════════════════════╣
    ║                                               ║
    ║  [1] Générer un implant                       ║
    ║  [2] Lister les sessions                      ║
    ║  [3] Interagir avec une session               ║
    ║  [4] Démarrer un listener                     ║
    ║  [5] Arrêter un listener                      ║
    ║  [6] Vérifier l'installation                  ║
    ║  [7] Installer Sliver                         ║
    ║                                               ║
    ║  [0] Retour au menu principal                 ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
            """, "yellow")
            
            choice = input("\nSliver > ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                os_type = input("OS (windows/linux/darwin) [windows]: ").strip() or "windows"
                lhost = input("LHOST: ").strip()
                lport = int(input("LPORT [4444]: ").strip() or "4444")
                sliver.generate_implant(os_type, lhost=lhost, lport=lport)
                input("\nAppuyez sur Entrée pour continuer...")
            elif choice == "2":
                sessions = sliver.list_sessions()
                print_color(f"\nSessions actives: {len(sessions)}", "green")
                for s in sessions:
                    print(f"  • {s}")
                input("\nAppuyez sur Entrée pour continuer...")
            elif choice == "3":
                session_id = input("Session ID: ").strip()
                sliver.interact_session(session_id)
            elif choice == "4":
                port = int(input("Port [443]: ").strip() or "443")
                sliver.start_listener(lport=port)
                input("\nAppuyez sur Entrée pour continuer...")
            elif choice == "6":
                sliver.check_installation()
                input("\nAppuyez sur Entrée pour continuer...")
            elif choice == "7" and not sliver.installed:
                sliver.install()
                input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_mythic(self):
        """Lance l'intégration Mythic C2"""
        print_color("\n[+] Chargement de l'intégration Mythic C2...", "purple")
        try:
            from integrations.c2_frameworks.mythic_api import MythicAPI
            mythic = MythicAPI()
            # Menu similaire à Sliver
            print_color("[!] Menu interactif Mythic à implémenter", "yellow")
            input("\nAppuyez sur Entrée pour continuer...")
        except ImportError:
            print_color("[!] Module Mythic non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_covenant(self):
        """Lance l'intégration Covenant C2"""
        print_color("\n[+] Chargement de l'intégration Covenant C2...", "green")
        try:
            from integrations.c2_frameworks.covenant_api import CovenantAPI
            covenant = CovenantAPI()
            print_color("[!] Menu interactif Covenant à implémenter", "yellow")
            input("\nAppuyez sur Entrée pour continuer...")
        except ImportError:
            print_color("[!] Module Covenant non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_evasion(self):
        """Lance le menu des outils d'évasion"""
        print_color("\n[+] Chargement des outils d'évasion...", "cyan")
        while True:
            clear_screen()
            print_color("""
    ╔═══════════════════════════════════════════════╗
    ║              OUTILS D'ÉVASION                 ║
    ╠═══════════════════════════════════════════════╣
    ║                                               ║
    ║  [1] AMSI.fail - Générateur de bypass         ║
    ║  [2] PEzor - Obfuscation PE                   ║
    ║  [3] ScareCrow - EDR bypass                   ║
    ║                                               ║
    ║  [0] Retour au menu principal                 ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
            """, "cyan")
            
            choice = input("\nEvasion > ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._launch_amsifail()
            elif choice == "2":
                self._launch_pezor()
            elif choice == "3":
                self._launch_scarecrow()
    
    def _launch_amsifail(self):
        """Lance AMSI.fail"""
        try:
            from integrations.evasion_tools.amsi_fail_api import AmsiFailAPI
            amsi = AmsiFailAPI()
            amsi.display_menu()
        except ImportError:
            print_color("[!] Module AMSI.fail non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_pezor(self):
        """Lance PEzor"""
        try:
            from integrations.evasion_tools.pezor_wrapper import PEzorWrapper
            pezor = PEzorWrapper()
            pezor.display_menu()
        except ImportError:
            print_color("[!] Module PEzor non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_scarecrow(self):
        """Lance ScareCrow"""
        try:
            from integrations.evasion_tools.scarecrow_wrapper import ScareCrowWrapper
            scarecrow = ScareCrowWrapper()
            scarecrow.display_menu()
        except ImportError:
            print_color("[!] Module ScareCrow non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_pivoting(self):
        """Lance le menu des outils de pivoting"""
        print_color("\n[+] Chargement des outils de pivoting...", "blue")
        while True:
            clear_screen()
            print_color("""
    ╔═══════════════════════════════════════════════╗
    ║              OUTILS DE PIVOTING               ║
    ╠═══════════════════════════════════════════════╣
    ║                                               ║
    ║  [1] Chisel - Tunnel SOCKS5                   ║
    ║  [2] Ligolo-ng - Pivoting avancé              ║
    ║  [3] SOCKS Proxy Manager                      ║
    ║                                               ║
    ║  [0] Retour au menu principal                 ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
            """, "blue")
            
            choice = input("\nPivoting > ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._launch_chisel()
            elif choice == "2":
                self._launch_ligolo()
            elif choice == "3":
                self._launch_socks_proxy()
    
    def _launch_chisel(self):
        """Lance Chisel"""
        try:
            from integrations.pivoting.chisel_manager import ChiselManager
            chisel = ChiselManager()
            chisel.display_menu()
        except ImportError:
            print_color("[!] Module Chisel non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_ligolo(self):
        """Lance Ligolo-ng"""
        try:
            from integrations.pivoting.ligolo_manager import LigoloManager
            ligolo = LigoloManager()
            ligolo.display_menu()
        except ImportError:
            print_color("[!] Module Ligolo-ng non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_socks_proxy(self):
        """Lance SOCKS Proxy Manager"""
        try:
            from integrations.pivoting.socks_proxy import SocksProxy
            socks = SocksProxy()
            socks.display_menu()
        except ImportError:
            print_color("[!] Module SOCKS Proxy non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_postex_advanced(self):
        """Lance le menu post-exploitation avancée"""
        print_color("\n[+] Chargement de la post-exploitation avancée...", "magenta")
        while True:
            clear_screen()
            print_color("""
    ╔═══════════════════════════════════════════════╗
    ║          POST-EXPLOITATION AVANCÉE            ║
    ╠═══════════════════════════════════════════════╣
    ║                                               ║
    ║  [1] BloodHound - Collecte AD                 ║
    ║  [2] Rubeus - Attaques Kerberos               ║
    ║  [3] Seatbelt - Énumération Windows           ║
    ║                                               ║
    ║  [0] Retour au menu principal                 ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
            """, "magenta")
            
            choice = input("\nPostEx-Adv > ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._launch_bloodhound()
            elif choice == "2":
                self._launch_rubeus()
            elif choice == "3":
                self._launch_seatbelt()
    
    def _launch_bloodhound(self):
        """Lance BloodHound"""
        try:
            from integrations.post_exploitation.bloodhound_ingestor import BloodHoundIngestor
            bh = BloodHoundIngestor()
            bh.display_menu()
        except ImportError:
            print_color("[!] Module BloodHound non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_rubeus(self):
        """Lance Rubeus"""
        try:
            from integrations.post_exploitation.rubeus_wrapper import RubeusWrapper
            rubeus = RubeusWrapper()
            rubeus.display_menu()
        except ImportError:
            print_color("[!] Module Rubeus non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_seatbelt(self):
        """Lance Seatbelt"""
        try:
            from integrations.post_exploitation.seatbelt_wrapper import SeatbeltWrapper
            seatbelt = SeatbeltWrapper()
            seatbelt.display_menu()
        except ImportError:
            print_color("[!] Module Seatbelt non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def launch_opsec(self):
        """Lance le menu OpSec"""
        print_color("\n[+] Chargement des modules OpSec...", "green")
        while True:
            clear_screen()
            print_color("""
    ╔═══════════════════════════════════════════════╗
    ║                 MODULES OPSEC                 ║
    ╠═══════════════════════════════════════════════╣
    ║                                               ║
    ║  [1] Beacon Jitter - Gestion des intervalles  ║
    ║  [2] Domain Fronting - Masquage C2            ║
    ║  [3] Encryption - Chiffrement                 ║
    ║  [4] Key Rotation - Rotation des clés         ║
    ║                                               ║
    ║  [0] Retour au menu principal                 ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
            """, "green")
            
            choice = input("\nOpSec > ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._launch_jitter()
            elif choice == "2":
                self._launch_fronting()
            elif choice == "3":
                self._launch_encryption()
            elif choice == "4":
                self._launch_key_rotation()
    
    def _launch_jitter(self):
        """Lance Beacon Jitter"""
        try:
            from opsec.beacon_jitter import BeaconJitter
            jitter = BeaconJitter()
            jitter.display_menu()
        except ImportError:
            print_color("[!] Module Beacon Jitter non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_fronting(self):
        """Lance Domain Fronting"""
        try:
            from opsec.domain_fronting import DomainFronting
            fronting = DomainFronting()
            fronting.display_menu()
        except ImportError:
            print_color("[!] Module Domain Fronting non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_encryption(self):
        """Lance Encryption Manager"""
        try:
            from opsec.encryption import EncryptionManager
            enc = EncryptionManager()
            enc.display_menu()
        except ImportError:
            print_color("[!] Module Encryption non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def _launch_key_rotation(self):
        """Lance Key Rotation"""
        try:
            from opsec.key_rotation import KeyRotation
            rotation = KeyRotation()
            rotation.display_menu()
        except ImportError:
            print_color("[!] Module Key Rotation non disponible", "red")
            input("\nAppuyez sur Entrée pour continuer...")
    
    def exit_framework(self):
        """Ferme proprement Korex"""
        print_color("\n[+] Arrêt de Korex...", "green")
        
        # Vérifier s'il y a des sessions actives
        active = self.sessions.get_active_count()
        if active > 0:
            print_color(f"[!] Attention: {active} session(s) toujours active(s)", "yellow")
            confirm = input("Voulez-vous vraiment quitter ? (y/N): ").lower()
            if confirm != 'y':
                print_color("[+] Retour au menu principal", "blue")
                return
        
        self.running = False
        print_color("\n[+] Au revoir !", "cyan")
        time.sleep(1)
        clear_screen()