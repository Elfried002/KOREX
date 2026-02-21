#!/usr/bin/env python3
# Korex - Covenant C2 Integration
# https://github.com/cobbr/Covenant

import os
import sys
import json
import time
import requests
import subprocess
from typing import Dict, List, Optional, Any
from pathlib import Path

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp, ensure_dir, random_string
except ImportError:
    # Fallback
    def print_success(msg): print(f"✅ {msg}")
    def print_error(msg): print(f"❌ {msg}")
    def print_info(msg): print(f"ℹ️ {msg}")
    def print_warning(msg): print(f"⚠️ {msg}")
    def get_timestamp(): 
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    def ensure_dir(path): 
        os.makedirs(path, exist_ok=True)
        return path
    def random_string(l=8): 
        import random, string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=l))

class CovenantAPI:
    """
    Intégration avec Covenant C2 (.NET Framework)
    https://github.com/cobbr/Covenant
    """
    
    def __init__(self,
                 server_url: str = "https://localhost:7443",
                 username: str = "korex",
                 password: str = "korex123",
                 use_docker: bool = True):
        """
        Initialise l'API Covenant
        
        Args:
            server_url: URL du serveur Covenant
            username: Nom d'utilisateur
            password: Mot de passe
            use_docker: Utiliser Docker pour Covenant
        """
        self.name = "Covenant C2"
        self.description = ".NET command and control framework"
        
        self.server_url = server_url.rstrip('/')
        self.username = username
        self.password = password
        self.use_docker = use_docker
        
        # Configuration
        self.config_dir = "/etc/korex/covenant"
        self.data_dir = "/usr/share/korex/data/covenant"
        self.covenant_path = "/opt/korex-tools/Covenant"
        
        # État
        self.token = None
        self.authenticated = False
        self.grunts = []
        self.listeners = []
        self.launchers = []
        self.tasks = []
        
        # Session HTTP
        self.session = requests.Session()
        self.session.verify = False  # Désactiver vérification SSL pour dev
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        
        # Vérifier l'installation
        self.installed = self.check_installation()
    
    def check_installation(self) -> bool:
        """
        Vérifie si Covenant est installé
        
        Returns:
            bool: True si installé
        """
        if self.use_docker:
            # Vérifier si l'image Docker existe
            result = subprocess.run(
                ["docker", "images", "cobbr/covenant", "-q"],
                capture_output=True, text=True
            )
            if result.stdout.strip():
                print_success("Covenant (Docker) détecté")
                return True
        
        if os.path.exists(self.covenant_path):
            print_success("Covenant détecté")
            return True
        
        print_warning("Covenant non trouvé")
        return False
    
    def install(self) -> bool:
        """
        Installe Covenant automatiquement
        
        Returns:
            bool: True si installation réussie
        """
        print_info("Installation de Covenant C2...")
        
        try:
            if self.use_docker:
                # Installation via Docker
                cmd = "docker pull cobbr/covenant:latest"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print_success("Image Docker Covenant téléchargée")
                    self.installed = True
                    return True
                else:
                    print_error(f"Échec téléchargement Docker: {result.stderr}")
                    return False
            else:
                # Installation depuis les sources
                cmd = f"git clone --recurse-submodules https://github.com/cobbr/Covenant {self.covenant_path}"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode != 0:
                    print_error(f"Git clone échoué: {result.stderr}")
                    return False
                
                # Compiler Covenant
                print_info("Compilation de Covenant...")
                cmd = f"cd {self.covenant_path}/Covenant && dotnet build"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print_success("Covenant compilé avec succès")
                    self.installed = True
                    return True
                else:
                    print_error(f"Échec compilation: {result.stderr}")
                    return False
                
        except Exception as e:
            print_error(f"Erreur installation: {e}")
            return False
    
    def start_server(self) -> bool:
        """
        Démarre le serveur Covenant
        
        Returns:
            bool: True si démarré
        """
        if not self.installed:
            print_error("Covenant n'est pas installé")
            return False
        
        print_info("Démarrage du serveur Covenant...")
        
        try:
            if self.use_docker:
                # Démarrer avec Docker
                cmd = [
                    "docker", "run", "-d",
                    "--name", "covenant",
                    "-p", "7443:7443",
                    "-p", "80:80",
                    "-p", "443:443",
                    "cobbr/covenant:latest"
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print_success("Serveur Covenant démarré (Docker)")
                    
                    # Attendre que le serveur soit prêt
                    time.sleep(10)
                    
                    # Créer l'utilisateur par défaut
                    self._create_default_user()
                    
                    return True
                else:
                    print_error(f"Échec démarrage Docker: {result.stderr}")
                    return False
            else:
                # Démarrer depuis les sources
                cmd = f"cd {self.covenant_path}/Covenant && dotnet run"
                
                # Démarrer en arrière-plan
                subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                
                print_success("Serveur Covenant démarré")
                
                # Attendre que le serveur soit prêt
                time.sleep(10)
                
                return True
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def _create_default_user(self):
        """Crée un utilisateur par défaut dans Covenant"""
        try:
            # Attendre que l'API soit disponible
            time.sleep(5)
            
            url = f"{self.server_url}/api/users/register"
            data = {
                'userName': self.username,
                'password': self.password,
                'confirmPassword': self.password
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code in [200, 201]:
                print_success(f"Utilisateur {self.username} créé")
            elif response.status_code == 400:
                # L'utilisateur existe déjà
                pass
                
        except Exception as e:
            print_warning(f"Création utilisateur: {e}")
    
    def stop_server(self) -> bool:
        """
        Arrête le serveur Covenant
        
        Returns:
            bool: True si arrêté
        """
        try:
            if self.use_docker:
                cmd = ["docker", "stop", "covenant"]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    cmd = ["docker", "rm", "covenant"]
                    subprocess.run(cmd, capture_output=True)
                    print_success("Serveur Covenant arrêté")
                    return True
                else:
                    print_error(f"Échec arrêt Docker: {result.stderr}")
                    return False
            else:
                # Trouver et tuer le processus
                cmd = "pkill -f Covenant"
                subprocess.run(cmd, shell=True)
                print_success("Serveur Covenant arrêté")
                return True
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def authenticate(self) -> bool:
        """
        S'authentifie auprès de Covenant
        
        Returns:
            bool: True si authentifié
        """
        if self.authenticated and self.token:
            return True
        
        try:
            url = f"{self.server_url}/api/users/login"
            data = {
                'userName': self.username,
                'password': self.password
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code == 200:
                result = response.json()
                self.token = result.get('covenantToken')
                self.session.headers.update({'Authorization': f"Bearer {self.token}"})
                self.authenticated = True
                
                print_success(f"Authentifié en tant que {self.username}")
                return True
            else:
                print_error(f"Authentification échouée: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print_error(f"Impossible de se connecter à {self.server_url}")
            return False
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def get_grunts(self, refresh: bool = True) -> List[Dict]:
        """
        Récupère la liste des grunts (sessions)
        
        Args:
            refresh: Forcer le rafraîchissement
            
        Returns:
            List[Dict]: Liste des grunts
        """
        if not self.authenticate():
            return []
        
        if refresh:
            try:
                url = f"{self.server_url}/api/grunts"
                response = self.session.get(url)
                
                if response.status_code == 200:
                    self.grunts = response.json()
                    
                    # Ajouter des informations supplémentaires
                    for grunt in self.grunts:
                        grunt['framework'] = 'covenant'
                        grunt['id'] = grunt.get('id')
                        grunt['name'] = grunt.get('name')
                        grunt['status'] = grunt.get('status')
                        grunt['last_seen'] = grunt.get('lastCheckIn')
                else:
                    print_warning("Impossible de récupérer les grunts")
                    
            except Exception as e:
                print_error(f"Erreur: {e}")
        
        return self.grunts
    
    def get_listeners(self) -> List[Dict]:
        """
        Récupère la liste des listeners
        
        Returns:
            List[Dict]: Liste des listeners
        """
        if not self.authenticate():
            return []
        
        try:
            url = f"{self.server_url}/api/listeners"
            response = self.session.get(url)
            
            if response.status_code == 200:
                self.listeners = response.json()
            else:
                self.listeners = []
                
        except Exception:
            self.listeners = []
        
        return self.listeners
    
    def create_listener(self,
                        name: str,
                        bind_port: int = 443,
                        bind_address: str = "0.0.0.0",
                        connect_address: Optional[str] = None) -> Optional[Dict]:
        """
        Crée un nouveau listener
        
        Args:
            name: Nom du listener
            bind_port: Port d'écoute
            bind_address: Adresse d'écoute
            connect_address: Adresse de connexion (pour les implants)
            
        Returns:
            Optional[Dict]: Informations du listener
        """
        if not self.authenticate():
            return None
        
        if not connect_address:
            connect_address = bind_address
        
        try:
            url = f"{self.server_url}/api/listeners/http"
            data = {
                'name': name,
                'bindAddress': bind_address,
                'bindPort': bind_port,
                'connectAddress': connect_address,
                'connectPort': bind_port
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code in [200, 201]:
                listener = response.json()
                print_success(f"Listener {name} créé sur le port {bind_port}")
                return listener
            else:
                print_error(f"Échec création listener: {response.status_code}")
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def delete_listener(self, listener_id: str) -> bool:
        """
        Supprime un listener
        
        Args:
            listener_id: ID du listener
            
        Returns:
            bool: True si supprimé
        """
        if not self.authenticate():
            return False
        
        try:
            url = f"{self.server_url}/api/listeners/{listener_id}"
            response = self.session.delete(url)
            
            if response.status_code == 204:
                print_success(f"Listener {listener_id} supprimé")
                return True
            else:
                print_error(f"Échec suppression: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def get_launchers(self) -> List[Dict]:
        """
        Récupère les launchers disponibles
        
        Returns:
            List[Dict]: Liste des launchers
        """
        if not self.authenticate():
            return []
        
        try:
            url = f"{self.server_url}/api/launchers"
            response = self.session.get(url)
            
            if response.status_code == 200:
                self.launchers = response.json()
            else:
                self.launchers = []
                
        except Exception:
            self.launchers = []
        
        return self.launchers
    
    def generate_launcher(self,
                          launcher_type: str = "binary",
                          listener_id: str = None,
                          dotnet_version: str = "net40") -> Optional[str]:
        """
        Génère un launcher
        
        Args:
            launcher_type: Type de launcher (binary, powershell, msbuild, wmic)
            listener_id: ID du listener à utiliser
            dotnet_version: Version .NET (net35, net40)
            
        Returns:
            Optional[str]: Launcher généré
        """
        if not self.authenticate():
            return None
        
        if not listener_id and self.listeners:
            listener_id = self.listeners[0].get('id')
        
        try:
            url = f"{self.server_url}/api/launchers/{launcher_type}"
            
            # Paramètres selon le type
            params = {
                'listenerId': listener_id,
                'dotNetVersion': dotnet_version
            }
            
            if launcher_type == "binary":
                params['outputKind'] = 'ConsoleApplication'
                params['compress'] = True
            elif launcher_type == "powershell":
                params['base64'] = True
            
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                launcher = response.json()
                return launcher.get('launcherString')
            else:
                print_error(f"Échec génération launcher: {response.status_code}")
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def interact_grunt(self, grunt_id: str, command: str) -> Optional[Dict]:
        """
        Interagit avec un grunt
        
        Args:
            grunt_id: ID du grunt
            command: Commande à exécuter
            
        Returns:
            Optional[Dict]: Résultat
        """
        if not self.authenticate():
            return None
        
        try:
            # Créer une tâche
            url = f"{self.server_url}/api/grunts/{grunt_id}/tasks"
            data = {
                'command': command
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code in [200, 201]:
                task = response.json()
                task_id = task.get('id')
                
                # Attendre le résultat
                return self._wait_for_task(grunt_id, task_id)
            else:
                print_error(f"Échec création tâche: {response.status_code}")
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def _wait_for_task(self, grunt_id: str, task_id: str, timeout: int = 30) -> Optional[Dict]:
        """
        Attend le résultat d'une tâche
        
        Args:
            grunt_id: ID du grunt
            task_id: ID de la tâche
            timeout: Timeout en secondes
            
        Returns:
            Optional[Dict]: Résultat
        """
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                url = f"{self.server_url}/api/grunts/{grunt_id}/tasks/{task_id}"
                response = self.session.get(url)
                
                if response.status_code == 200:
                    task = response.json()
                    
                    if task.get('status') == 'Completed':
                        return task.get('output')
                    elif task.get('status') == 'Error':
                        print_error("Erreur tâche")
                        return None
                
                time.sleep(1)
                
            except Exception:
                pass
        
        print_warning("Timeout attente résultat")
        return None
    
    def display_status(self):
        """Affiche le statut détaillé"""
        print_info("\n📊 STATUT COVENANT C2")
        print_info("═" * 40)
        
        # Installation
        print_info(f"Installé: {'✅' if self.installed else '❌'}")
        print_info(f"Authentifié: {'✅' if self.authenticated else '❌'}")
        
        if self.authenticated:
            # Grunts
            grunts = self.get_grunts()
            print_info(f"Grunts actifs: {len(grunts)}")
            
            for grunt in grunts[:5]:
                status = "✅" if grunt.get('status') == 'Active' else "❌"
                print(f"  {status} {grunt.get('name')}: {grunt.get('userDomain')}\\{grunt.get('userName')}")
            
            if len(grunts) > 5:
                print(f"  • ... et {len(grunts)-5} autres")
            
            # Listeners
            listeners = self.get_listeners()
            print_info(f"Listeners: {len(listeners)}")
            
            for listener in listeners:
                print(f"  • {listener.get('name')}: {listener.get('bindAddress')}:{listener.get('bindPort')}")


# Point d'entrée pour test
if __name__ == "__main__":
    covenant = CovenantAPI()
    
    if not covenant.installed:
        print_info("Installation de Covenant...")
        covenant.install()
    
    covenant.display_status()