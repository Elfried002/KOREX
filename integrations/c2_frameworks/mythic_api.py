#!/usr/bin/env python3
# Korex - Mythic C2 Integration
# https://github.com/its-a-feature/Mythic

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

class MythicAPI:
    """
    Intégration avec Mythic C2 Framework
    Utilise l'API REST de Mythic pour la gestion des opérations
    """
    
    def __init__(self, 
                 server_url: str = "https://localhost:7443",
                 api_key: Optional[str] = None,
                 username: Optional[str] = None,
                 password: Optional[str] = None):
        """
        Initialise l'API Mythic
        
        Args:
            server_url: URL du serveur Mythic
            api_key: Clé API (si authentification par clé)
            username: Nom d'utilisateur (si authentification par mot de passe)
            password: Mot de passe (si authentification par mot de passe)
        """
        self.name = "Mythic C2"
        self.description = "Cross-platform post-exploit C2 framework"
        
        self.server_url = server_url.rstrip('/')
        self.api_key = api_key
        self.username = username
        self.password = password
        
        # Configuration
        self.config_dir = "/etc/korex/mythic"
        self.data_dir = "/usr/share/korex/data/mythic"
        self.mythic_path = "/opt/korex-tools/Mythic"
        
        # État
        self.token = None
        self.user_id = None
        self.authenticated = False
        self.callbacks = []
        self.tasks = []
        self.payloads = []
        self.operators = []
        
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
        Vérifie si Mythic est installé
        
        Returns:
            bool: True si installé
        """
        if os.path.exists(self.mythic_path):
            print_success("Mythic C2 détecté")
            return True
        else:
            print_warning("Mythic C2 non trouvé")
            return False
    
    def install(self) -> bool:
        """
        Installe Mythic automatiquement
        
        Returns:
            bool: True si installation réussie
        """
        print_info("Installation de Mythic C2...")
        
        try:
            # Cloner le dépôt
            cmd = f"git clone https://github.com/its-a-feature/Mythic.git {self.mythic_path}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode != 0:
                print_error(f"Git clone échoué: {result.stderr}")
                return False
            
            # Installer les dépendances
            print_info("Installation des dépendances Mythic...")
            
            # Docker (recommandé)
            cmd = f"cd {self.mythic_path} && sudo ./install_docker.sh"
            subprocess.run(cmd, shell=True)
            
            # Python
            cmd = f"cd {self.mythic_path}/Mythic && pip install -r requirements.txt"
            subprocess.run(cmd, shell=True)
            
            print_success("Mythic C2 installé avec succès")
            self.installed = True
            return True
            
        except Exception as e:
            print_error(f"Erreur installation: {e}")
            return False
    
    def authenticate(self) -> bool:
        """
        S'authentifie auprès du serveur Mythic
        
        Returns:
            bool: True si authentifié
        """
        if self.authenticated and self.token:
            return True
        
        try:
            if self.api_key:
                # Authentification par clé API
                self.session.headers.update({'apikey': self.api_key})
                self.authenticated = True
                print_success("Authentifié avec clé API")
                return True
                
            elif self.username and self.password:
                # Authentification par mot de passe
                url = f"{self.server_url}/api/v1.4/auth/login"
                data = {
                    'username': self.username,
                    'password': self.password
                }
                
                response = self.session.post(url, json=data)
                
                if response.status_code == 200:
                    result = response.json()
                    self.token = result.get('token')
                    self.user_id = result.get('user_id')
                    
                    self.session.headers.update({'Authorization': f"Bearer {self.token}"})
                    self.authenticated = True
                    
                    print_success(f"Authentifié en tant que {self.username}")
                    return True
                else:
                    print_error(f"Authentification échouée: {response.status_code}")
                    return False
            else:
                print_error("Aucune méthode d'authentification fournie")
                return False
                
        except requests.exceptions.ConnectionError:
            print_error(f"Impossible de se connecter à {self.server_url}")
            return False
        except Exception as e:
            print_error(f"Erreur authentification: {e}")
            return False
    
    def start_server(self) -> bool:
        """
        Démarre le serveur Mythic
        
        Returns:
            bool: True si démarré
        """
        if not self.installed:
            print_error("Mythic n'est pas installé")
            return False
        
        print_info("Démarrage du serveur Mythic...")
        
        try:
            # Utiliser Docker Compose
            cmd = f"cd {self.mythic_path} && sudo docker-compose up -d"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print_success("Serveur Mythic démarré")
                
                # Attendre que le serveur soit prêt
                time.sleep(5)
                
                # Vérifier que le serveur répond
                if self.authenticate():
                    return True
                else:
                    print_warning("Serveur démarré mais authentification impossible")
                    return True
            else:
                print_error(f"Échec démarrage: {result.stderr}")
                return False
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def stop_server(self) -> bool:
        """
        Arrête le serveur Mythic
        
        Returns:
            bool: True si arrêté
        """
        try:
            cmd = f"cd {self.mythic_path} && sudo docker-compose down"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print_success("Serveur Mythic arrêté")
                self.authenticated = False
                self.token = None
                return True
            else:
                print_error(f"Échec arrêt: {result.stderr}")
                return False
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return False
    
    def get_payload_types(self) -> List[Dict]:
        """
        Récupère les types de payloads disponibles
        
        Returns:
            List[Dict]: Liste des types de payloads
        """
        if not self.authenticate():
            return []
        
        try:
            url = f"{self.server_url}/api/v1.4/payloadtypes"
            response = self.session.get(url)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('payloadtypes', [])
            else:
                print_warning(f"Impossible de récupérer les payloads types: {response.status_code}")
                return []
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return []
    
    def create_payload(self,
                       payload_type: str,
                       c2_profile: str,
                       lhost: str,
                       lport: int,
                       filename: Optional[str] = None,
                       parameters: Optional[Dict] = None) -> Optional[Dict]:
        """
        Crée un nouveau payload
        
        Args:
            payload_type: Type de payload (ex: 'poseidon', 'apollo')
            c2_profile: Profil C2 (ex: 'http', 'https', 'smb')
            lhost: IP du serveur C2
            lport: Port du serveur C2
            filename: Nom du fichier de sortie
            parameters: Paramètres supplémentaires
            
        Returns:
            Optional[Dict]: Informations du payload créé
        """
        if not self.authenticate():
            return None
        
        if not filename:
            filename = f"mythic_{get_timestamp()}.exe"
        
        print_info(f"Création du payload {payload_type}...")
        
        try:
            url = f"{self.server_url}/api/v1.4/payloads"
            
            # Construction du payload
            data = {
                'payload_type': payload_type,
                'c2_profiles': [c2_profile],
                'filename': filename,
                'build_parameters': parameters or {},
                'callback_host': lhost,
                'callback_port': lport
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code == 200:
                result = response.json()
                payload = result.get('payload', {})
                
                # Récupérer l'UUID du payload
                payload_uuid = payload.get('uuid')
                
                if payload_uuid:
                    # Attendre que la build soit terminée
                    self._wait_for_payload(payload_uuid)
                    
                    # Télécharger le payload
                    self._download_payload(payload_uuid, filename)
                
                print_success(f"Payload créé: {filename}")
                return payload
            else:
                print_error(f"Échec création payload: {response.status_code}")
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def _wait_for_payload(self, payload_uuid: str, timeout: int = 60):
        """
        Attend que la build du payload soit terminée
        
        Args:
            payload_uuid: UUID du payload
            timeout: Timeout en secondes
        """
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                url = f"{self.server_url}/api/v1.4/payloads/{payload_uuid}"
                response = self.session.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    status = data.get('build_status')
                    
                    if status == 'success':
                        print_success("Build terminée")
                        return
                    elif status == 'error':
                        print_error("Erreur build")
                        return
                
                time.sleep(2)
                
            except Exception:
                pass
        
        print_warning("Timeout build payload")
    
    def _download_payload(self, payload_uuid: str, filename: str) -> bool:
        """
        Télécharge un payload
        
        Args:
            payload_uuid: UUID du payload
            filename: Nom du fichier
            
        Returns:
            bool: True si téléchargé
        """
        try:
            url = f"{self.server_url}/api/v1.4/payloads/{payload_uuid}/download"
            response = self.session.get(url)
            
            if response.status_code == 200:
                output_path = f"{self.data_dir}/{filename}"
                
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                
                print_success(f"Payload téléchargé: {output_path}")
                return True
            else:
                print_error("Échec téléchargement payload")
                return False
                
        except Exception as e:
            print_error(f"Erreur téléchargement: {e}")
            return False
    
    def list_callbacks(self, refresh: bool = True) -> List[Dict]:
        """
        Liste les callbacks actifs
        
        Args:
            refresh: Forcer le rafraîchissement
            
        Returns:
            List[Dict]: Liste des callbacks
        """
        if not self.authenticate():
            return []
        
        if refresh:
            try:
                url = f"{self.server_url}/api/v1.4/callbacks"
                response = self.session.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    self.callbacks = data.get('callbacks', [])
                    
                    # Ajouter des informations supplémentaires
                    for cb in self.callbacks:
                        cb['framework'] = 'mythic'
                else:
                    print_warning("Impossible de récupérer les callbacks")
                    
            except Exception as e:
                print_error(f"Erreur: {e}")
        
        return self.callbacks
    
    def interact_callback(self, callback_id: str, command: str) -> Optional[Dict]:
        """
        Exécute une commande sur un callback
        
        Args:
            callback_id: ID du callback
            command: Commande à exécuter
            
        Returns:
            Optional[Dict]: Résultat de la commande
        """
        if not self.authenticate():
            return None
        
        try:
            # Créer une tâche
            url = f"{self.server_url}/api/v1.4/tasks"
            data = {
                'callback_id': callback_id,
                'command': command
            }
            
            response = self.session.post(url, json=data)
            
            if response.status_code == 200:
                task = response.json().get('task')
                task_id = task.get('id')
                
                # Attendre le résultat
                return self._wait_for_task(task_id)
            else:
                print_error(f"Échec exécution commande: {response.status_code}")
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def _wait_for_task(self, task_id: str, timeout: int = 30) -> Optional[Dict]:
        """
        Attend le résultat d'une tâche
        
        Args:
            task_id: ID de la tâche
            timeout: Timeout en secondes
            
        Returns:
            Optional[Dict]: Résultat de la tâche
        """
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                url = f"{self.server_url}/api/v1.4/tasks/{task_id}"
                response = self.session.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    task = data.get('task')
                    
                    if task.get('status') == 'completed':
                        return task.get('response')
                    elif task.get('status') == 'error':
                        print_error("Erreur tâche")
                        return None
                
                time.sleep(1)
                
            except Exception:
                pass
        
        print_warning("Timeout attente résultat")
        return None
    
    def get_operators(self) -> List[Dict]:
        """
        Récupère la liste des opérateurs
        
        Returns:
            List[Dict]: Liste des opérateurs
        """
        if not self.authenticate():
            return []
        
        try:
            url = f"{self.server_url}/api/v1.4/operators"
            response = self.session.get(url)
            
            if response.status_code == 200:
                data = response.json()
                self.operators = data.get('operators', [])
                return self.operators
            else:
                return []
                
        except Exception:
            return []
    
    def get_c2_profiles(self) -> List[Dict]:
        """
        Récupère les profils C2 disponibles
        
        Returns:
            List[Dict]: Liste des profils C2
        """
        if not self.authenticate():
            return []
        
        try:
            url = f"{self.server_url}/api/v1.4/c2profiles"
            response = self.session.get(url)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('c2profiles', [])
            else:
                return []
                
        except Exception:
            return []
    
    def display_status(self):
        """Affiche le statut détaillé"""
        print_info("\n📊 STATUT MYTHIC C2")
        print_info("═" * 40)
        
        # Installation
        print_info(f"Installé: {'✅' if self.installed else '❌'}")
        print_info(f"Authentifié: {'✅' if self.authenticated else '❌'}")
        
        if self.authenticated:
            # Callbacks
            callbacks = self.list_callbacks()
            print_info(f"Callbacks actifs: {len(callbacks)}")
            
            for cb in callbacks[:5]:
                print(f"  • {cb.get('id')}: {cb.get('user')}@{cb.get('host')}")
            
            if len(callbacks) > 5:
                print(f"  • ... et {len(callbacks)-5} autres")
            
            # Payloads disponibles
            payload_types = self.get_payload_types()
            print_info(f"Types de payloads: {len(payload_types)}")
            
            for pt in payload_types[:3]:
                print(f"  • {pt.get('name')}: {pt.get('description', '')[:50]}")
            
            # Opérateurs
            operators = self.get_operators()
            print_info(f"Opérateurs: {len(operators)}")


# Point d'entrée pour test
if __name__ == "__main__":
    mythic = MythicAPI()
    
    if not mythic.installed:
        print_info("Installation de Mythic...")
        mythic.install()
    
    mythic.display_status()