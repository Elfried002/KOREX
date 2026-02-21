#!/usr/bin/env python3
# Korex - Session Manager
# Version 2.0 avec support des nouvelles intégrations C2

import os
import time
import json
import subprocess
from datetime import datetime
from utils.logger import log
from utils.ascii_art import print_color
from core.config_manager import ConfigManager

class SessionManager:
    """
    Gestionnaire de sessions unifié pour Korex
    Agrège les sessions de Metasploit, Empire, Covenant, Sliver, Mythic
    """
    
    def __init__(self):
        """Initialisation du gestionnaire de sessions"""
        self.config = ConfigManager()
        self.sessions = {
            'metasploit': [],
            'empire': [],
            'covenant': [],
            'sliver': [],
            'mythic': []
        }
        self.last_update = None
        
        # Couleurs par framework
        self.framework_colors = {
            'metasploit': 'red',
            'empire': 'blue',
            'covenant': 'green',
            'sliver': 'yellow',
            'mythic': 'purple'
        }
        
        # Créer le répertoire de sessions
        self.sessions_dir = os.path.expanduser("~/.korex/sessions")
        os.makedirs(self.sessions_dir, exist_ok=True)
    
    def update_all(self):
        """Met à jour toutes les sessions depuis tous les C2"""
        self.update_metasploit_sessions()
        self.update_empire_sessions()
        self.update_covenant_sessions()
        self.update_sliver_sessions()
        self.update_mythic_sessions()
        
        self.last_update = datetime.now()
        self.save_sessions()
    
    def update_metasploit_sessions(self):
        """Récupère les sessions Metasploit via msfrpc"""
        try:
            # Version simplifiée - dans la réalité, utiliser msfrpc
            cmd = "msfconsole -q -x 'sessions -l; exit' -r"
            result = subprocess.run(
                cmd, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            # Parser le output
            sessions = []
            lines = result.stdout.split('\n')
            for line in lines:
                if 'meterpreter' in line or 'shell' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        session = {
                            'id': f"MSF-{parts[0]}",
                            'framework': 'metasploit',
                            'raw_id': parts[0],
                            'type': 'meterpreter' if 'meterpreter' in line else 'shell',
                            'info': line,
                            'host': parts[3] if len(parts) > 3 else 'unknown',
                            'port': parts[4] if len(parts) > 4 else 'unknown',
                            'last_seen': datetime.now().isoformat(),
                            'status': 'active',
                            'color': self.framework_colors['metasploit']
                        }
                        sessions.append(session)
            
            self.sessions['metasploit'] = sessions
            
        except Exception as e:
            log(f"Erreur mise à jour Metasploit: {e}", "error")
    
    def update_empire_sessions(self):
        """Récupère les sessions Empire via API"""
        try:
            # À implémenter avec empire-api
            self.sessions['empire'] = []
        except Exception as e:
            log(f"Erreur mise à jour Empire: {e}", "error")
    
    def update_covenant_sessions(self):
        """Récupère les sessions Covenant via API"""
        try:
            # Tenter d'utiliser l'intégration Covenant
            try:
                from integrations.c2_frameworks.covenant_api import CovenantAPI
                covenant = CovenantAPI()
                
                if covenant.authenticate():
                    grunts = covenant.get_grunts(refresh=True)
                    
                    sessions = []
                    for grunt in grunts:
                        session = {
                            'id': f"COV-{grunt.get('id', 'unknown')}",
                            'framework': 'covenant',
                            'raw_id': grunt.get('id'),
                            'name': grunt.get('name'),
                            'host': grunt.get('ipAddress', 'unknown'),
                            'user': grunt.get('userName', 'unknown'),
                            'status': grunt.get('status', 'active'),
                            'last_seen': grunt.get('lastCheckIn'),
                            'color': self.framework_colors['covenant']
                        }
                        sessions.append(session)
                    
                    self.sessions['covenant'] = sessions
            except ImportError:
                self.sessions['covenant'] = []
                
        except Exception as e:
            log(f"Erreur mise à jour Covenant: {e}", "error")
            self.sessions['covenant'] = []
    
    def update_sliver_sessions(self):
        """Récupère les sessions Sliver"""
        try:
            try:
                from integrations.c2_frameworks.sliver_api import SliverAPI
                sliver = SliverAPI()
                
                if sliver.installed:
                    sliver_sessions = sliver.list_sessions(refresh=True)
                    
                    sessions = []
                    for s in sliver_sessions:
                        session = {
                            'id': f"SLV-{s.get('id', 'unknown')}",
                            'framework': 'sliver',
                            'raw_id': s.get('id'),
                            'name': s.get('name'),
                            'host': s.get('remote', 'unknown'),
                            'user': s.get('username', 'unknown'),
                            'transport': s.get('transport'),
                            'last_seen': datetime.now().isoformat(),
                            'status': 'active',
                            'color': self.framework_colors['sliver']
                        }
                        sessions.append(session)
                    
                    self.sessions['sliver'] = sessions
            except ImportError:
                self.sessions['sliver'] = []
                
        except Exception as e:
            log(f"Erreur mise à jour Sliver: {e}", "error")
            self.sessions['sliver'] = []
    
    def update_mythic_sessions(self):
        """Récupère les sessions Mythic"""
        try:
            try:
                from integrations.c2_frameworks.mythic_api import MythicAPI
                mythic = MythicAPI()
                
                if mythic.authenticate():
                    callbacks = mythic.list_callbacks(refresh=True)
                    
                    sessions = []
                    for cb in callbacks:
                        session = {
                            'id': f"MYT-{cb.get('id', 'unknown')}",
                            'framework': 'mythic',
                            'raw_id': cb.get('id'),
                            'host': cb.get('host', 'unknown'),
                            'user': cb.get('user', 'unknown'),
                            'last_seen': cb.get('last_checkin'),
                            'status': cb.get('status', 'active'),
                            'color': self.framework_colors['mythic']
                        }
                        sessions.append(session)
                    
                    self.sessions['mythic'] = sessions
            except ImportError:
                self.sessions['mythic'] = []
                
        except Exception as e:
            log(f"Erreur mise à jour Mythic: {e}", "error")
            self.sessions['mythic'] = []
    
    def get_all_sessions(self):
        """Retourne toutes les sessions de tous les frameworks"""
        self.update_all()
        
        all_sessions = []
        for framework, sessions in self.sessions.items():
            for session in sessions:
                session['framework'] = framework
                all_sessions.append(session)
        
        return all_sessions
    
    def get_active_count(self):
        """Retourne le nombre total de sessions actives"""
        count = 0
        for sessions in self.sessions.values():
            count += len(sessions)
        return count
    
    def display_sessions(self):
        """Affiche toutes les sessions de façon formatée"""
        sessions = self.get_all_sessions()
        
        if not sessions:
            print_color("\n[!] Aucune session active trouvée", "yellow")
            print("[+] Vérifiez que vos listeners sont actifs")
            return
        
        # En-tête
        print_color(f"""
 ═══════════════════════════════════════════════════════════
                     SESSIONS ACTIVES                        
 ═══════════════════════════════════════════════════════════
   {len(sessions)} session(s) active(s) - Dernière mise à jour: {datetime.now().strftime('%H:%M:%S')}
 ═══════════════════════════════════════════════════════════
        """, "green")
        
        # Tableau des sessions
        print(f"{'ID':<15} {'Framework':<12} {'Hôte':<20} {'Utilisateur':<20} {'Statut':<10}")
        print("-" * 80)
        
        for session in sessions:
            framework = session.get('framework', 'unknown')
            color = self.framework_colors.get(framework, 'white')
            
            print_color(
                f"{session.get('id', 'N/A'):<15} "
                f"{framework:<12} "
                f"{session.get('host', 'unknown'):<20} "
                f"{session.get('user', 'N/A'):<20} "
                f"{session.get('status', 'active'):<10}", 
                color
            )
        
        print()
    
    def interact_with_session(self, session_id, command=None):
        """
        Interagit avec une session spécifique
        
        Args:
            session_id (str): ID de la session (ex: 'MSF-01', 'SLV-123')
            command (str): Commande à exécuter (optionnel)
        """
        # Extraire le framework et l'ID
        if '-' in session_id:
            framework_prefix, sid = session_id.split('-', 1)
            
            if framework_prefix.upper() == 'MSF':
                return self.interact_metasploit(sid, command)
            elif framework_prefix.upper() == 'EMP':
                return self.interact_empire(sid, command)
            elif framework_prefix.upper() == 'COV':
                return self.interact_covenant(sid, command)
            elif framework_prefix.upper() == 'SLV':
                return self.interact_sliver(sid, command)
            elif framework_prefix.upper() == 'MYT':
                return self.interact_mythic(sid, command)
            else:
                print_color(f"[!] Framework inconnu: {framework_prefix}", "red")
        else:
            print_color(f"[!] Format de session invalide: {session_id}", "red")
    
    def interact_metasploit(self, session_id, command=None):
        """Interagit avec une session Metasploit"""
        if command:
            # Exécuter une commande spécifique
            cmd = f"msfconsole -q -x 'sessions -i {session_id} -c \"{command}\"; exit'"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            print(result.stdout)
            return result.stdout
        else:
            # Mode interactif
            print_color(f"[+] Connexion à la session Metasploit {session_id}", "green")
            print_color("[+] Tapez 'exit' pour revenir à Korex", "yellow")
            
            cmd = f"msfconsole -q -x 'sessions -i {session_id}'"
            os.system(cmd)
    
    def interact_empire(self, session_id, command=None):
        """Interagit avec une session Empire"""
        print_color(f"[+] Connexion à la session Empire {session_id}", "blue")
        print_color("[!] Fonctionnalité à implémenter", "yellow")
        return None
    
    def interact_covenant(self, session_id, command=None):
        """Interagit avec une session Covenant"""
        try:
            from integrations.c2_frameworks.covenant_api import CovenantAPI
            covenant = CovenantAPI()
            
            if covenant.authenticate():
                if command:
                    result = covenant.interact_grunt(session_id, command)
                    print(result)
                    return result
                else:
                    print_color(f"[+] Connexion à la session Covenant {session_id}", "green")
                    print_color("[!] Mode interactif Covenant à implémenter", "yellow")
                    return None
        except ImportError:
            print_color("[!] Intégration Covenant non disponible", "red")
            return None
    
    def interact_sliver(self, session_id, command=None):
        """Interagit avec une session Sliver"""
        try:
            from integrations.c2_frameworks.sliver_api import SliverAPI
            sliver = SliverAPI()
            
            if sliver.installed:
                if command:
                    result = sliver.interact_session(session_id, command)
                    print(result)
                    return result
                else:
                    print_color(f"[+] Connexion à la session Sliver {session_id}", "yellow")
                    sliver.interact_session(session_id)
                    return None
        except ImportError:
            print_color("[!] Intégration Sliver non disponible", "red")
            return None
    
    def interact_mythic(self, session_id, command=None):
        """Interagit avec une session Mythic"""
        try:
            from integrations.c2_frameworks.mythic_api import MythicAPI
            mythic = MythicAPI()
            
            if mythic.authenticate():
                if command:
                    result = mythic.interact_callback(session_id, command)
                    print(result)
                    return result
                else:
                    print_color(f"[+] Connexion à la session Mythic {session_id}", "purple")
                    print_color("[!] Mode interactif Mythic à implémenter", "yellow")
                    return None
        except ImportError:
            print_color("[!] Intégration Mythic non disponible", "red")
            return None
    
    def save_sessions(self):
        """Sauvegarde les sessions dans un fichier"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            session_file = os.path.join(self.sessions_dir, f"sessions_{timestamp}.json")
            
            # Préparer les données pour la sauvegarde
            data = {
                'timestamp': datetime.now().isoformat(),
                'total': self.get_active_count(),
                'sessions': self.sessions
            }
            
            with open(session_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
                
            log(f"Sessions sauvegardées dans {session_file}", "info")
            
        except Exception as e:
            log(f"Erreur sauvegarde sessions: {e}", "error")
    
    def kill_session(self, session_id):
        """Tue une session spécifique"""
        if '-' in session_id:
            framework_prefix, sid = session_id.split('-', 1)
            
            if framework_prefix.upper() == 'MSF':
                # Tuer session Metasploit
                cmd = f"msfconsole -q -x 'sessions -k {sid}; exit'"
                subprocess.run(cmd, shell=True)
                print_color(f"[+] Session {session_id} tuée", "green")
                
            elif framework_prefix.upper() == 'SLV':
                # Tuer session Sliver
                try:
                    from integrations.c2_frameworks.sliver_api import SliverAPI
                    sliver = SliverAPI()
                    sliver.kill_session(sid)
                except:
                    print_color(f"[!] Impossible de tuer la session {session_id}", "red")
                    
            elif framework_prefix.upper() == 'COV':
                # Tuer session Covenant
                try:
                    from integrations.c2_frameworks.covenant_api import CovenantAPI
                    covenant = CovenantAPI()
                    # À implémenter
                    print_color(f"[!] Killing Covenant session not implemented", "yellow")
                except:
                    pass
            else:
                print_color(f"[!] Impossible de tuer la session {session_id}", "red")
        else:
            print_color(f"[!] Format de session invalide: {session_id}", "red")