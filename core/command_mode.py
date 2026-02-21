#!/usr/bin/env python3
# Korex - Single Command Mode
# Version 2.0 avec support des nouvelles commandes

import sys
import shlex
import argparse
from utils.ascii_art import print_color
from core.help_system import HelpSystem
from utils.logger import log

class CommandMode:
    """
    Gestionnaire du mode commande unique
    Permet d'exécuter des commandes sans entrer dans le menu interactif
    Usage: sudo korex <commande> [options]
    """
    
    def __init__(self):
        """Initialisation du mode commande"""
        self.help = HelpSystem()
        
        # Dictionnaire des commandes disponibles
        self.commands = {
            # ===== Modules existants =====
            'recon': self.run_recon,
            'payload': self.run_payload,
            'c2': self.run_c2,
            'sessions': self.run_sessions,
            'exploit': self.run_exploit,
            'postex': self.run_postex,
            'report': self.run_report,
            
            # ===== Modules RATs =====
            'traditional': self.run_traditional,
            'modern': self.run_modern,
            'fileless': self.run_fileless,
            
            # ===== NOUVELLES INTÉGRATIONS C2 =====
            'sliver': self.run_sliver,
            'mythic': self.run_mythic,
            'covenant': self.run_covenant,
            
            # ===== NOUVEAUX OUTILS D'ÉVASION =====
            'amsifail': self.run_amsifail,
            'pezor': self.run_pezor,
            'scarecrow': self.run_scarecrow,
            
            # ===== NOUVEAUX OUTILS DE PIVOTING =====
            'chisel': self.run_chisel,
            'ligolo': self.run_ligolo,
            
            # ===== NOUVEAUX OUTILS POST-EXPLOITATION =====
            'bloodhound': self.run_bloodhound,
            'rubeus': self.run_rubeus,
            'seatbelt': self.run_seatbelt,
            
            # ===== NOUVEAUX MODULES OPSEC =====
            'jitter': self.run_jitter,
            'fronting': self.run_fronting,
            'encrypt': self.run_encrypt,
            'rotate': self.run_rotate,
            
            # ===== Help =====
            'help': self.run_help
        }
    
    def execute(self, command_line):
        """
        Point d'entrée principal pour l'exécution d'une commande
        
        Args:
            command_line (str): Ligne de commande complète
        """
        try:
            # Cas spécial: help seul
            if command_line == "help":
                self.show_global_help()
                return
            
            # Découper la commande en respectant les guillemets
            parts = shlex.split(command_line)
            if not parts:
                return
            
            main_command = parts[0].lower()
            args = parts[1:] if len(parts) > 1 else []
            
            # Vérifier si la commande existe
            if main_command in self.commands:
                print_color(f"[+] Exécution de '{main_command}'...", "blue")
                self.commands[main_command](args)
            else:
                print_color(f"[!] Commande inconnue : '{main_command}'", "red")
                print_color("[?] Utilisez 'korex help' pour voir les commandes disponibles", "yellow")
                sys.exit(1)
                
        except Exception as e:
            print_color(f"[!] Erreur lors de l'exécution : {e}", "red")
            sys.exit(1)
    
    def show_global_help(self):
        """Affiche l'aide globale du mode commande"""
        print_color("""
╔═══════════════════════════════════════════════════════════╗
║              KOREX v2.0 - MODE COMMANDE UNIQUE            ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║           Syntaxe: korex <commande> [options]             ║
║                                                           ║
║       MODULES GÉNÉRAUX:                                   ║
║   ─────────────────────────────────────────────────────   ║
║  recon     → Lance un scan réseau                         ║
║  payload   → Génère un payload générique (msfvenom)       ║
║  c2        → Gère les listeners C2                        ║
║  sessions  → Liste et interagit avec les sessions         ║
║  exploit   → Lance un exploit automatique                 ║
║  postex    → Exécute des modules de post-exploitation     ║
║  report    → Génère un rapport                            ║
║                                                           ║
║      MODULES RATS SPÉCIALISÉS:                            ║
║   ─────────────────────────────────────────────────────   ║
║  traditional → RATs traditionnels (DarkComet, njRAT)      ║
║  modern      → RATs C2 modernes (Cobalt Strike, Sliver)   ║
║  fileless    → RATs fileless/memory-resident              ║
║                                                           ║
║      INTÉGRATIONS C2:                                     ║
║   ─────────────────────────────────────────────────────   ║
║  sliver      → Intégration Sliver C2                      ║
║  mythic      → Intégration Mythic C2                      ║
║  covenant    → Intégration Covenant C2                    ║
║                                                           ║
║      OUTILS D'ÉVASION:                                    ║
║   ─────────────────────────────────────────────────────   ║
║  amsifail    → Générateur de bypass AMSI                  ║
║  pezor       → Obfuscation PE (PEzor)                     ║
║  scarecrow   → Générateur EDR bypass (ScareCrow)          ║
║                                                           ║
║      OUTILS DE PIVOTING:                                  ║
║   ─────────────────────────────────────────────────────   ║
║  chisel      → Tunnel SOCKS5 (Chisel)                     ║
║  ligolo      → Pivoting avancé (Ligolo-ng)                ║
║                                                           ║
║      POST-EXPLOITATION AVANCÉE:                           ║
║   ─────────────────────────────────────────────────────   ║
║  bloodhound  → Collecte AD pour BloodHound                ║
║  rubeus      → Attaques Kerberos (Rubeus)                 ║
║  seatbelt    → Énumération Windows (Seatbelt)             ║
║                                                           ║
║       MODULES OPSEC:                                      ║
║   ─────────────────────────────────────────────────────   ║
║  jitter      → Configuration beacon jitter                ║
║  fronting    → Domain fronting via CDN                    ║
║  encrypt     → Chiffrement des communications             ║
║  rotate      → Rotation automatique des clés              ║
║                                                           ║
║  help        → Affiche cette aide                         ║
║                                                           ║
║  Pour plus de détails: korex help <commande>              ║
║  Exemple: korex help sliver                               ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """, "cyan")
    
    def run_help(self, args):
        """Affiche l'aide pour une commande spécifique"""
        if not args:
            self.show_global_help()
            return
        
        topic = args[0].lower()
        self.help.show_command_help(topic)
    
    # ======= Modules existants =======
    
    def run_recon(self, args):
        """Exécute le module de reconnaissance en mode commande"""
        from modules import recon
        recon.run_command_mode(args)
    
    def run_payload(self, args):
        """Exécute le module de génération de payloads en mode commande"""
        from modules import payload_factory
        payload_factory.run_command_mode(args)
    
    def run_c2(self, args):
        """Exécute le module C2 en mode commande"""
        from modules import c2_controller
        c2_controller.run_command_mode(args)
    
    def run_sessions(self, args):
        """Exécute le module de gestion des sessions en mode commande"""
        from modules import session_aggregator
        session_aggregator.run_command_mode(args)
    
    def run_exploit(self, args):
        """Exécute le module d'exploitation en mode commande"""
        from modules import exploitation
        exploitation.run_command_mode(args)
    
    def run_postex(self, args):
        """Exécute le module de post-exploitation en mode commande"""
        from modules import postex
        postex.run_command_mode(args)
    
    def run_report(self, args):
        """Exécute le module de génération de rapports en mode commande"""
        from modules import report_engine
        report_engine.run_command_mode(args)
    
    # ======= Modules RATs =======
    
    def run_traditional(self, args):
        """Exécute le module RATs traditionnels en mode commande"""
        from modules.rats import traditional_rat
        traditional_rat.run_command_mode(args)
    
    def run_modern(self, args):
        """Exécute le module RATs C2 modernes en mode commande"""
        from modules.rats import modern_c2_rat
        modern_c2_rat.run_command_mode(args)
    
    def run_fileless(self, args):
        """Exécute le module RATs fileless en mode commande"""
        from modules.rats import fileless_rat
        fileless_rat.run_command_mode(args)
    
    # ======= NOUVELLES INTÉGRATIONS C2 =======
    
    def run_sliver(self, args):
        """Exécute l'intégration Sliver C2"""
        try:
            from integrations.c2_frameworks.sliver_api import SliverAPI
            sliver = SliverAPI()
            
            parser = argparse.ArgumentParser(description='Sliver C2 Integration')
            parser.add_argument('--generate', action='store_true', help='Générer un implant')
            parser.add_argument('--os', default='windows', help='OS cible (windows, linux, darwin)')
            parser.add_argument('--lhost', help='IP du serveur')
            parser.add_argument('--lport', type=int, default=4444, help='Port du serveur')
            parser.add_argument('--list-sessions', action='store_true', help='Lister les sessions')
            parser.add_argument('--interact', help='Interagir avec une session')
            parser.add_argument('--command', help='Commande à exécuter')
            
            parsed = parser.parse_args(args)
            
            if parsed.generate:
                sliver.generate_implant(parsed.os, lhost=parsed.lhost, lport=parsed.lport)
            elif parsed.list_sessions:
                sliver.list_sessions()
            elif parsed.interact:
                sliver.interact_session(parsed.interact, parsed.command)
            else:
                sliver.display_status()
                
        except ImportError:
            print_color("[!] Module Sliver non disponible", "red")
    
    def run_mythic(self, args):
        """Exécute l'intégration Mythic C2"""
        try:
            from integrations.c2_frameworks.mythic_api import MythicAPI
            
            parser = argparse.ArgumentParser(description='Mythic C2 Integration')
            parser.add_argument('--auth', action='store_true', help='S\'authentifier')
            parser.add_argument('--username', help='Nom d\'utilisateur')
            parser.add_argument('--password', help='Mot de passe')
            parser.add_argument('--generate', action='store_true', help='Générer un payload')
            parser.add_argument('--payload-type', default='poseidon', help='Type de payload')
            parser.add_argument('--list-callbacks', action='store_true', help='Lister les callbacks')
            
            parsed = parser.parse_args(args)
            
            mythic = MythicAPI()
            
            if parsed.auth:
                mythic.username = parsed.username or input("Username: ")
                mythic.password = parsed.password or input("Password: ")
                mythic.authenticate()
            elif parsed.generate:
                lhost = input("LHOST: ")
                lport = int(input("LPORT: "))
                mythic.create_payload(parsed.payload_type, 'http', lhost, lport)
            elif parsed.list_callbacks:
                mythic.list_callbacks()
            else:
                mythic.display_status()
                
        except ImportError:
            print_color("[!] Module Mythic non disponible", "red")
    
    def run_covenant(self, args):
        """Exécute l'intégration Covenant C2"""
        try:
            from integrations.c2_frameworks.covenant_api import CovenantAPI
            
            parser = argparse.ArgumentParser(description='Covenant C2 Integration')
            parser.add_argument('--auth', action='store_true', help='S\'authentifier')
            parser.add_argument('--username', default='korex', help='Nom d\'utilisateur')
            parser.add_argument('--password', default='korex123', help='Mot de passe')
            parser.add_argument('--list-grunts', action='store_true', help='Lister les grunts')
            parser.add_argument('--create-listener', action='store_true', help='Créer un listener')
            parser.add_argument('--port', type=int, default=443, help='Port du listener')
            
            parsed = parser.parse_args(args)
            
            covenant = CovenantAPI()
            
            if parsed.auth:
                covenant.username = parsed.username
                covenant.password = parsed.password
                covenant.authenticate()
            elif parsed.list_grunts:
                covenant.get_grunts()
            elif parsed.create_listener:
                name = input("Nom du listener: ")
                covenant.create_listener(name, parsed.port)
            else:
                covenant.display_status()
                
        except ImportError:
            print_color("[!] Module Covenant non disponible", "red")
    
    # ======= OUTILS D'ÉVASION =======
    
    def run_amsifail(self, args):
        """Exécute l'intégration AMSI.fail"""
        try:
            from integrations.evasion_tools.amsi_fail_api import AmsiFailAPI
            
            parser = argparse.ArgumentParser(description='AMSI.fail Generator')
            parser.add_argument('--bypass', default='amsi', help='Type (amsi, wldp, etw, combined)')
            parser.add_argument('--technique', default='reflection', help='Technique de bypass')
            parser.add_argument('--format', default='powershell', help='Format (powershell, csharp)')
            
            parsed = parser.parse_args(args)
            
            amsi = AmsiFailAPI()
            
            if parsed.bypass == 'amsi':
                result = amsi.generate_amsi_bypass(parsed.technique, format=parsed.format)
            elif parsed.bypass == 'wldp':
                result = amsi.generate_wldp_bypass(parsed.format)
            elif parsed.bypass == 'etw':
                result = amsi.generate_etw_bypass(parsed.format)
            else:
                result = amsi.generate_combined(format=parsed.format)
            
            if result:
                print("\n" + "="*60)
                print(result)
                print("="*60)
                
        except ImportError:
            print_color("[!] Module AMSI.fail non disponible", "red")
    
    def run_pezor(self, args):
        """Exécute l'intégration PEzor"""
        try:
            from integrations.evasion_tools.pezor_wrapper import PEzorWrapper
            
            parser = argparse.ArgumentParser(description='PEzor Obfuscation')
            parser.add_argument('--input', required=True, help='Fichier d\'entrée')
            parser.add_argument('--output', help='Fichier de sortie')
            parser.add_argument('--techniques', default='unhook,antidebug', help='Techniques séparées par des virgules')
            
            parsed = parser.parse_args(args)
            
            pezor = PEzorWrapper()
            techniques = [t.strip() for t in parsed.techniques.split(',')]
            
            pezor.obfuscate(parsed.input, parsed.output, techniques)
            
        except ImportError:
            print_color("[!] Module PEzor non disponible", "red")
    
    def run_scarecrow(self, args):
        """Exécute l'intégration ScareCrow"""
        try:
            from integrations.evasion_tools.scarecrow_wrapper import ScareCrowWrapper
            
            parser = argparse.ArgumentParser(description='ScareCrow EDR Bypass')
            parser.add_argument('--type', default='binary', help='Type (binary, dll, shellcode, powershell)')
            parser.add_argument('--lhost', required=True, help='IP du listener')
            parser.add_argument('--lport', type=int, required=True, help='Port du listener')
            parser.add_argument('--domain', help='Domaine pour signature')
            
            parsed = parser.parse_args(args)
            
            scarecrow = ScareCrowWrapper()
            scarecrow.generate_payload(
                parsed.type, 
                parsed.lhost, 
                parsed.lport, 
                domain=parsed.domain
            )
            
        except ImportError:
            print_color("[!] Module ScareCrow non disponible", "red")
    
    # ======= OUTILS DE PIVOTING =======
    
    def run_chisel(self, args):
        """Exécute l'intégration Chisel"""
        try:
            from integrations.pivoting.chisel_manager import ChiselManager
            
            parser = argparse.ArgumentParser(description='Chisel Tunnel')
            parser.add_argument('--server', action='store_true', help='Démarrer le serveur')
            parser.add_argument('--port', type=int, default=8080, help='Port du serveur')
            parser.add_argument('--client', action='store_true', help='Générer commande client')
            parser.add_argument('--server-ip', help='IP du serveur')
            
            parsed = parser.parse_args(args)
            
            chisel = ChiselManager()
            
            if parsed.server:
                chisel.start_server(parsed.port)
            elif parsed.client and parsed.server_ip:
                print(chisel.generate_client_command(parsed.server_ip, parsed.port))
            else:
                chisel.display_status()
                
        except ImportError:
            print_color("[!] Module Chisel non disponible", "red")
    
    def run_ligolo(self, args):
        """Exécute l'intégration Ligolo-ng"""
        try:
            from integrations.pivoting.ligolo_manager import LigoloManager
            
            parser = argparse.ArgumentParser(description='Ligolo-ng Pivoting')
            parser.add_argument('--proxy', action='store_true', help='Démarrer le proxy')
            parser.add_argument('--port', type=int, default=11601, help='Port du proxy')
            parser.add_argument('--agent', action='store_true', help='Générer un agent')
            parser.add_argument('--os', default='windows', help='OS pour l\'agent')
            parser.add_argument('--route', help='Ajouter une route (CIDR)')
            
            parsed = parser.parse_args(args)
            
            ligolo = LigoloManager()
            
            if parsed.proxy:
                ligolo.start_proxy(parsed.port)
            elif parsed.agent:
                ligolo.generate_agent(parsed.os)
            elif parsed.route:
                ligolo.add_route(parsed.route)
            else:
                ligolo.display_status()
                
        except ImportError:
            print_color("[!] Module Ligolo-ng non disponible", "red")
    
    # ======= POST-EXPLOITATION AVANCÉE =======
    
    def run_bloodhound(self, args):
        """Exécute l'intégration BloodHound"""
        try:
            from integrations.post_exploitation.bloodhound_ingestor import BloodHoundIngestor
            
            parser = argparse.ArgumentParser(description='BloodHound Ingestor')
            parser.add_argument('--sharphound', action='store_true', help='Collecte via SharpHound')
            parser.add_argument('--session', help='Session ID')
            parser.add_argument('--python', action='store_true', help='Collecte via BloodHound.py')
            parser.add_argument('--domain', help='Domaine')
            parser.add_argument('--username', help='Nom d\'utilisateur')
            parser.add_argument('--password', help='Mot de passe')
            
            parsed = parser.parse_args(args)
            
            bh = BloodHoundIngestor()
            
            if parsed.sharphound and parsed.session:
                bh.collect_sharphound(parsed.session)
            elif parsed.python and parsed.domain and parsed.username and parsed.password:
                bh.collect_bloodhound_py(parsed.domain, parsed.username, parsed.password)
            else:
                bh.display_summary()
                
        except ImportError:
            print_color("[!] Module BloodHound non disponible", "red")
    
    def run_rubeus(self, args):
        """Exécute l'intégration Rubeus"""
        try:
            from integrations.post_exploitation.rubeus_wrapper import RubeusWrapper
            
            parser = argparse.ArgumentParser(description='Rubeus Kerberos Toolkit')
            parser.add_argument('--kerberoast', action='store_true', help='Kerberoast')
            parser.add_argument('--session', required=True, help='Session ID')
            parser.add_argument('--asreproast', action='store_true', help='AS-REP Roast')
            parser.add_argument('--dump-tickets', action='store_true', help='Dump tickets')
            
            parsed = parser.parse_args(args)
            
            rubeus = RubeusWrapper()
            rubeus.upload_to_session(parsed.session)
            
            if parsed.kerberoast:
                rubeus.kerberoast(parsed.session)
            elif parsed.asreproast:
                rubeus.asreproast(parsed.session)
            elif parsed.dump_tickets:
                rubeus.dump_tickets(parsed.session)
                
        except ImportError:
            print_color("[!] Module Rubeus non disponible", "red")
    
    def run_seatbelt(self, args):
        """Exécute l'intégration Seatbelt"""
        try:
            from integrations.post_exploitation.seatbelt_wrapper import SeatbeltWrapper
            
            parser = argparse.ArgumentParser(description='Seatbelt Windows Enumeration')
            parser.add_argument('--command', help='Commande à exécuter')
            parser.add_argument('--session', required=True, help='Session ID')
            parser.add_argument('--group', help='Groupe de commandes')
            
            parsed = parser.parse_args(args)
            
            seatbelt = SeatbeltWrapper()
            seatbelt.upload_to_session(parsed.session)
            
            if parsed.command:
                seatbelt.run_command(parsed.session, parsed.command)
            elif parsed.group:
                seatbelt.run_group(parsed.session, parsed.group)
                
        except ImportError:
            print_color("[!] Module Seatbelt non disponible", "red")
    
    # ======= MODULES OPSEC =======
    
    def run_jitter(self, args):
        """Exécute le module Beacon Jitter"""
        try:
            from opsec.beacon_jitter import BeaconJitter
            
            parser = argparse.ArgumentParser(description='Beacon Jitter Configuration')
            parser.add_argument('--generate', action='store_true', help='Générer un intervalle')
            parser.add_argument('--beacon-id', help='ID du beacon')
            parser.add_argument('--config', action='store_true', help='Voir configuration')
            parser.add_argument('--set', nargs='+', help='Modifier paramètre (key=value)')
            
            parsed = parser.parse_args(args)
            
            jitter = BeaconJitter()
            
            if parsed.generate and parsed.beacon_id:
                interval = jitter.calculate_next_interval(parsed.beacon_id)
                print_color(f"Prochain intervalle: {interval:.1f}s", "green")
            elif parsed.config:
                config = jitter.get_config()
                for key, value in config.items():
                    print(f"  {key}: {value}")
            elif parsed.set:
                params = {}
                for item in parsed.set:
                    if '=' in item:
                        k, v = item.split('=', 1)
                        params[k] = int(v) if v.isdigit() else v
                jitter.set_config(**params)
            else:
                jitter.display_status()
                
        except ImportError:
            print_color("[!] Module Beacon Jitter non disponible", "red")
    
    def run_fronting(self, args):
        """Exécute le module Domain Fronting"""
        try:
            from opsec.domain_fronting import DomainFronting
            
            parser = argparse.ArgumentParser(description='Domain Fronting')
            parser.add_argument('--test', action='store_true', help='Tester un fronting')
            parser.add_argument('--front', help='Domaine front-end')
            parser.add_argument('--target', default='www.google.com', help='Domaine cible')
            parser.add_argument('--find', action='store_true', help='Trouver fronting fonctionnel')
            
            parsed = parser.parse_args(args)
            
            fronting = DomainFronting()
            
            if parsed.test and parsed.front:
                fronting.test_fronting(parsed.front, parsed.target)
            elif parsed.find:
                fronting.find_working_front(parsed.target)
            else:
                fronting.display_status()
                
        except ImportError:
            print_color("[!] Module Domain Fronting non disponible", "red")
    
    def run_encrypt(self, args):
        """Exécute le module Encryption"""
        try:
            from opsec.encryption import EncryptionManager
            
            parser = argparse.ArgumentParser(description='Encryption Manager')
            parser.add_argument('--generate-key', action='store_true', help='Générer une clé')
            parser.add_argument('--encrypt', action='store_true', help='Chiffrer des données')
            parser.add_argument('--decrypt', action='store_true', help='Déchiffrer')
            parser.add_argument('--data', help='Données à traiter')
            parser.add_argument('--key', help='ID de la clé')
            
            parsed = parser.parse_args(args)
            
            enc = EncryptionManager()
            
            if parsed.generate_key:
                key_id = enc.generate_symmetric_key()
                print_color(f"Clé générée: {key_id}", "green")
            elif parsed.encrypt and parsed.data:
                result = enc.encrypt(parsed.data)
                print_color(f"Résultat: {result['data']}", "green")
            elif parsed.decrypt and parsed.data and parsed.key:
                result = enc.decrypt({"data": parsed.data, "key_id": parsed.key, "encoding": "base64"}, parsed.key)
                print_color(f"Résultat: {result}", "green")
            else:
                keys = enc.list_keys()
                print_color(f"Clés disponibles: {keys}", "cyan")
                
        except ImportError:
            print_color("[!] Module Encryption non disponible", "red")
    
    def run_rotate(self, args):
        """Exécute le module Key Rotation"""
        try:
            from opsec.key_rotation import KeyRotation
            
            parser = argparse.ArgumentParser(description='Key Rotation Service')
            parser.add_argument('--status', action='store_true', help='Statut du service')
            parser.add_argument('--start', action='store_true', help='Démarrer le service')
            parser.add_argument('--stop', action='store_true', help='Arrêter le service')
            parser.add_argument('--rotate', action='store_true', help='Effectuer rotation')
            
            parsed = parser.parse_args(args)
            
            rotate = KeyRotation()
            
            if parsed.start:
                rotate.start_rotation_service()
            elif parsed.stop:
                rotate.stop_rotation_service()
            elif parsed.rotate:
                rotate.perform_scheduled_rotation()
            else:
                stats = rotate.get_stats()
                for key, value in stats.items():
                    print(f"  {key}: {value}")
                
        except ImportError:
            print_color("[!] Module Key Rotation non disponible", "red")