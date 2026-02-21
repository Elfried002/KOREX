#!/usr/bin/env python3
# Korex - SOCKS Proxy Manager
# Version avec import conditionnel de socks

import os
import sys
import json
import time
import socket
import threading
import subprocess
import shutil
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp, ensure_dir, random_string, validate_ip, validate_port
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
    def validate_ip(ip): return True
    def validate_port(p): return True

# Import conditionnel de socks
try:
    import socks
    SOCKS_AVAILABLE = True
except ImportError:
    SOCKS_AVAILABLE = False
    socks = None
    print_warning("Module 'PySocks' non installé. Fonctionnalités SOCKS limitées.")

class SocksProxy:
    """
    Gestionnaire de proxy SOCKS
    - Support SOCKS4, SOCKS5
    - Chaînage de proxies
    - Rotation d'IP
    """
    
    def __init__(self):
        """Initialise le gestionnaire SOCKS"""
        self.name = "SOCKS Proxy"
        self.description = "SOCKS4/SOCKS5 proxy manager"
        
        # Configuration
        self.config_dir = "/etc/korex/socks"
        self.data_dir = "/usr/share/korex/data/socks"
        self.logs_dir = f"{self.data_dir}/logs"
        self.proxies_file = f"{self.config_dir}/proxies.json"
        
        # État
        self.proxies = []
        self.active_proxy = None
        self.proxy_chain = []
        self.rotation_enabled = False
        self.rotation_interval = 60
        self.rotation_thread = None
        self.rotation_running = False
        
        # Statistiques
        self.stats = {
            "total_proxies": 0,
            "active_proxies": 0,
            "requests": 0,
            "bytes_transferred": 0,
            "rotations": 0
        }
        
        # Verrou pour thread-safety
        self.lock = threading.Lock()
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        ensure_dir(self.logs_dir)
        
        # Charger les proxies
        self.load_proxies()
    
    def load_proxies(self):
        """Charge la liste des proxies depuis le fichier"""
        if os.path.exists(self.proxies_file):
            try:
                with open(self.proxies_file, 'r') as f:
                    data = json.load(f)
                    self.proxies = data.get('proxies', [])
                    self.stats["total_proxies"] = len(self.proxies)
                print_success(f"{len(self.proxies)} proxies chargés")
            except:
                pass
    
    def save_proxies(self):
        """Sauvegarde la liste des proxies"""
        try:
            with open(self.proxies_file, 'w') as f:
                json.dump({
                    'proxies': self.proxies,
                    'updated': get_timestamp()
                }, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde: {e}")
    
    def add_proxy(self,
                  proxy_type: str,
                  host: str,
                  port: int,
                  username: Optional[str] = None,
                  password: Optional[str] = None,
                  country: Optional[str] = None) -> bool:
        """
        Ajoute un proxy à la liste
        
        Args:
            proxy_type: socks4, socks5, http
            host: IP ou domaine
            port: Port
            username: Nom d'utilisateur (optionnel)
            password: Mot de passe (optionnel)
            country: Pays (optionnel)
            
        Returns:
            bool: True si ajouté
        """
        if not validate_ip(host) and not '.' in host:
            print_warning(f"Format d'hôte non standard: {host}")
        
        if not validate_port(port):
            print_error(f"Port {port} invalide")
            return False
        
        proxy = {
            'id': random_string(8),
            'type': proxy_type,
            'host': host,
            'port': port,
            'username': username,
            'password': password,
            'country': country,
            'added': get_timestamp(),
            'last_used': None,
            'failures': 0,
            'active': True
        }
        
        with self.lock:
            self.proxies.append(proxy)
            self.stats["total_proxies"] = len(self.proxies)
        
        self.save_proxies()
        print_success(f"Proxy {proxy_type}://{host}:{port} ajouté")
        return True
    
    def remove_proxy(self, proxy_id: str) -> bool:
        """
        Supprime un proxy
        
        Args:
            proxy_id: ID du proxy
            
        Returns:
            bool: True si supprimé
        """
        with self.lock:
            for i, proxy in enumerate(self.proxies):
                if proxy['id'] == proxy_id:
                    self.proxies.pop(i)
                    self.stats["total_proxies"] = len(self.proxies)
                    self.save_proxies()
                    print_success(f"Proxy {proxy_id} supprimé")
                    return True
        
        print_error(f"Proxy {proxy_id} non trouvé")
        return False
    
    def test_proxy(self, proxy: Dict, timeout: int = 5) -> bool:
        """
        Teste si un proxy fonctionne
        
        Args:
            proxy: Dictionnaire du proxy
            timeout: Timeout en secondes
            
        Returns:
            bool: True si fonctionnel
        """
        if not SOCKS_AVAILABLE:
            print_warning("Module PySocks non installé. Test de proxy impossible.")
            return False
        
        try:
            # Tester la connexion
            sock = socks.socksocket()
            sock.settimeout(timeout)
            
            if proxy['type'] == 'socks5':
                sock.set_proxy(socks.SOCKS5, proxy['host'], proxy['port'])
            elif proxy['type'] == 'socks4':
                sock.set_proxy(socks.SOCKS4, proxy['host'], proxy['port'])
            else:
                return False
            
            # Tenter de se connecter à un serveur connu
            sock.connect(('8.8.8.8', 53))
            sock.close()
            
            return True
            
        except:
            return False
    
    def test_all_proxies(self) -> Tuple[List[Dict], List[Dict]]:
        """
        Teste tous les proxies
        
        Returns:
            Tuple[List[Dict], List[Dict]]: (fonctionnels, défaillants)
        """
        if not SOCKS_AVAILABLE:
            print_error("Module PySocks non installé. Impossible de tester les proxies.")
            return [], []
        
        working = []
        failed = []
        
        print_info("Test des proxies...")
        
        for i, proxy in enumerate(self.proxies, 1):
            print_info(f"  [{i}/{len(self.proxies)}] Test {proxy['host']}:{proxy['port']}...")
            
            if self.test_proxy(proxy):
                proxy['active'] = True
                proxy['last_tested'] = get_timestamp()
                working.append(proxy)
                print_success(f"    ✓ Fonctionnel")
            else:
                proxy['active'] = False
                proxy['failures'] += 1
                failed.append(proxy)
                print_error(f"    ✗ Échec")
        
        with self.lock:
            self.stats["active_proxies"] = len(working)
        
        self.save_proxies()
        
        print_info(f"\nRésultat: {len(working)} fonctionnels, {len(failed)} défaillants")
        return working, failed
    
    def set_active_proxy(self, proxy_id: str) -> bool:
        """
        Définit le proxy actif
        
        Args:
            proxy_id: ID du proxy
            
        Returns:
            bool: True si défini
        """
        if not SOCKS_AVAILABLE:
            print_error("Module PySocks non installé. Configuration de proxy impossible.")
            return False
        
        for proxy in self.proxies:
            if proxy['id'] == proxy_id:
                if self.test_proxy(proxy):
                    with self.lock:
                        self.active_proxy = proxy
                        proxy['last_used'] = get_timestamp()
                    
                    print_success(f"Proxy actif: {proxy['type']}://{proxy['host']}:{proxy['port']}")
                    
                    # Configurer le proxy global
                    self._configure_global_proxy(proxy)
                    
                    return True
                else:
                    print_error("Proxy non fonctionnel")
                    return False
        
        print_error(f"Proxy {proxy_id} non trouvé")
        return False
    
    def _configure_global_proxy(self, proxy: Dict):
        """Configure le proxy global pour les sockets"""
        if not SOCKS_AVAILABLE:
            print_error("Module PySocks non installé. Impossible de configurer le proxy global.")
            return
        
        try:
            import socket
            
            # Remplacer le socket par défaut
            socks.set_default_proxy(
                socks.SOCKS5 if proxy['type'] == 'socks5' else socks.SOCKS4,
                proxy['host'],
                proxy['port']
            )
            socket.socket = socks.socksocket
            
            print_success("Proxy global configuré")
            
        except Exception as e:
            print_error(f"Erreur configuration proxy: {e}")
    
    def disable_global_proxy(self):
        """Désactive le proxy global"""
        if not SOCKS_AVAILABLE:
            print_info("Aucun proxy actif (PySocks non installé)")
            return
        
        try:
            import socket
            
            # Restaurer le socket original
            socks.set_default_proxy(None)
            socket.socket = socks._orig_socket
            
            with self.lock:
                self.active_proxy = None
            
            print_success("Proxy global désactivé")
            
        except Exception as e:
            print_error(f"Erreur désactivation proxy: {e}")
    
    def set_proxy_chain(self, proxy_ids: List[str]) -> bool:
        """
        Configure une chaîne de proxies
        
        Args:
            proxy_ids: Liste des IDs de proxies
            
        Returns:
            bool: True si chaîne configurée
        """
        if not SOCKS_AVAILABLE:
            print_error("Module PySocks non installé. Chaînage de proxies impossible.")
            return False
        
        chain = []
        
        for proxy_id in proxy_ids:
            for proxy in self.proxies:
                if proxy['id'] == proxy_id:
                    if self.test_proxy(proxy):
                        chain.append(proxy)
                    else:
                        print_error(f"Proxy {proxy_id} non fonctionnel")
                        return False
        
        with self.lock:
            self.proxy_chain = chain
        
        chain_str = " -> ".join([f"{p['host']}:{p['port']}" for p in chain])
        print_success(f"Chaîne de proxies configurée: {chain_str}")
        
        return True
    
    def enable_rotation(self, interval: int = 60):
        """
        Active la rotation automatique des proxies
        
        Args:
            interval: Intervalle en secondes
        """
        if not SOCKS_AVAILABLE:
            print_error("Module PySocks non installé. Rotation impossible.")
            return
        
        if self.rotation_running:
            print_warning("Rotation déjà active")
            return
        
        self.rotation_interval = interval
        self.rotation_enabled = True
        self.rotation_running = True
        
        self.rotation_thread = threading.Thread(target=self._rotation_worker)
        self.rotation_thread.daemon = True
        self.rotation_thread.start()
        
        print_success(f"Rotation automatique activée (intervalle: {interval}s)")
    
    def disable_rotation(self):
        """Désactive la rotation automatique"""
        self.rotation_enabled = False
        self.rotation_running = False
        if self.rotation_thread:
            self.rotation_thread.join(timeout=2)
        print_success("Rotation désactivée")
    
    def _rotation_worker(self):
        """Travailleur pour la rotation automatique"""
        while self.rotation_running:
            time.sleep(self.rotation_interval)
            
            if self.rotation_enabled and self.proxies and SOCKS_AVAILABLE:
                # Choisir un proxy aléatoire parmi les actifs
                active_proxies = [p for p in self.proxies if p.get('active', True)]
                
                if active_proxies:
                    import random
                    proxy = random.choice(active_proxies)
                    
                    with self.lock:
                        self.active_proxy = proxy
                        self.stats["rotations"] += 1
                    
                    print_info(f"Rotation vers {proxy['host']}:{proxy['port']}")
                    self._configure_global_proxy(proxy)
    
    def get_proxies(self) -> List[Dict]:
        """Retourne la liste des proxies"""
        return self.proxies
    
    def get_active_proxy(self) -> Optional[Dict]:
        """Retourne le proxy actif"""
        return self.active_proxy
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        return {
            **self.stats,
            "rotation_enabled": self.rotation_enabled,
            "rotation_interval": self.rotation_interval,
            "proxy_chain_length": len(self.proxy_chain),
            "socks_available": SOCKS_AVAILABLE
        }
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║               SOCKS PROXY MANAGER             ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Ajouter un proxy                         ║
║  [2] Supprimer un proxy                       ║
║  [3] Tester tous les proxies                  ║
║  [4] Définir le proxy actif                   ║
║  [5] Désactiver le proxy actif                ║
║  [6] Configurer une chaîne de proxies         ║
║  [7] Activer la rotation                      ║
║  [8] Désactiver la rotation                   ║
║  [9] Lister les proxies                       ║
║  [10] Statistiques                            ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            proxy_type = input("Type (socks4/socks5) [socks5]: ").strip() or "socks5"
            host = input("Hôte: ").strip()
            port = int(input("Port: ").strip())
            username = input("Username (optionnel): ").strip() or None
            password = input("Password (optionnel): ").strip() or None
            country = input("Pays (optionnel): ").strip() or None
            
            self.add_proxy(proxy_type, host, port, username, password, country)
        
        elif choice == "2":
            proxy_id = input("ID du proxy: ").strip()
            self.remove_proxy(proxy_id)
        
        elif choice == "3":
            self.test_all_proxies()
        
        elif choice == "4":
            proxy_id = input("ID du proxy: ").strip()
            self.set_active_proxy(proxy_id)
        
        elif choice == "5":
            self.disable_global_proxy()
        
        elif choice == "6":
            proxy_ids = input("IDs des proxies (séparés par des virgules): ").strip()
            id_list = [p.strip() for p in proxy_ids.split(',')]
            self.set_proxy_chain(id_list)
        
        elif choice == "7":
            interval = int(input("Intervalle (secondes) [60]: ").strip() or "60")
            self.enable_rotation(interval)
        
        elif choice == "8":
            self.disable_rotation()
        
        elif choice == "9":
            proxies = self.get_proxies()
            print_info(f"\nProxies ({len(proxies)}):")
            for p in proxies:
                status = "✓" if p.get('active', True) else "✗"
                print(f"  [{p['id']}] {status} {p['type']}://{p['host']}:{p['port']}")
        
        elif choice == "10":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")


# Point d'entrée pour test
if __name__ == "__main__":
    socks_proxy = SocksProxy()
    socks_proxy.display_menu()