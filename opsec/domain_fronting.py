#!/usr/bin/env python3
# Korex - Domain Fronting Manager
# Utilisation de CDN pour masquer les communications C2

import os
import sys
import json
import time
import random
import socket
import ssl
import requests
import threading
from typing import Dict, List, Optional, Tuple, Any
from urllib.parse import urlparse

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

class DomainFronting:
    """
    Gestionnaire de Domain Fronting
    - Utilisation de CDN (CloudFront, Azure, Akamai, CloudFlare)
    - Rotation des domaines front-end
    - Évitement des détections basées sur le SNI
    """
    
    def __init__(self):
        """Initialise le gestionnaire de domain fronting"""
        self.name = "Domain Fronting"
        self.description = "CDN-based communication hiding"
        
        # Configuration
        self.config_dir = "/etc/korex/fronting"
        self.data_dir = "/usr/share/korex/data/fronting"
        self.config_file = f"{self.config_dir}/fronting_config.json"
        self.domains_file = f"{self.config_dir}/domains.json"
        
        # CDN connus et leurs comportements
        self.cdn_providers = {
            "cloudfront": {
                "name": "Amazon CloudFront",
                "check": self._check_cloudfront,
                "headers": {"Host": None},  # Host à définir
                "sni_required": True,
                "port": 443
            },
            "azure": {
                "name": "Microsoft Azure CDN",
                "check": self._check_azure,
                "headers": {"Host": None},
                "sni_required": True,
                "port": 443
            },
            "akamai": {
                "name": "Akamai",
                "check": self._check_akamai,
                "headers": {"Host": None},
                "sni_required": True,
                "port": 443
            },
            "cloudflare": {
                "name": "CloudFlare",
                "check": self._check_cloudflare,
                "headers": {"Host": None},
                "sni_required": False,  # CloudFlare peut accepter sans SNI
                "port": 443
            },
            "fastly": {
                "name": "Fastly",
                "check": self._check_fastly,
                "headers": {"Host": None},
                "sni_required": True,
                "port": 443
            }
        }
        
        # Domaines front-end connus
        self.front_domains = {
            "cloudfront": [
                "cloudfront.net",
                "d1o1xvj9f9k8l5.cloudfront.net",
                "d2tyf1k6b7y8z3.cloudfront.net"
            ],
            "azure": [
                "azureedge.net",
                "azurefd.net",
                "trafficmanager.net"
            ],
            "akamai": [
                "akamaized.net",
                "akamaihd.net",
                "edgesuite.net"
            ],
            "cloudflare": [
                "cloudflare.com",
                "cloudflare.net",
                "cloudflare-ip.com"
            ],
            "fastly": [
                "fastly.net",
                "fastlylb.net",
                "global.fastly.net"
            ]
        }
        
        # Domaines cibles populaires (back-end)
        self.target_domains = [
            "google.com",
            "microsoft.com",
            "amazon.com",
            "azure.com",
            "cloudflare.com",
            "github.com",
            "stackoverflow.com",
            "reddit.com",
            "twitter.com",
            "facebook.com",
            "instagram.com",
            "linkedin.com",
            "netflix.com",
            "spotify.com",
            "dropbox.com"
        ]
        
        # État
        self.active_fronts = []
        self.config = self._default_config()
        self.rotation_thread = None
        self.rotation_running = False
        
        # Statistiques
        self.stats = {
            "total_fronts": 0,
            "successful_connections": 0,
            "failed_connections": 0,
            "rotations": 0,
            "detected_blocks": 0
        }
        
        # Verrou pour thread-safety
        self.lock = threading.Lock()
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        
        # Charger la configuration
        self._load_config()
        self._load_domains()
    
    def _default_config(self) -> Dict:
        """Configuration par défaut"""
        return {
            "cdn_provider": "cloudfront",
            "front_domain": None,
            "target_domain": "www.google.com",
            "port": 443,
            "path": "/",
            "method": "GET",
            "use_sni": True,
            "custom_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "*/*",
                "Accept-Language": "en-US,en;q=0.9",
                "Connection": "keep-alive"
            },
            "rotation_interval": 300,  # 5 minutes
            "auto_rotate": False,
            "verify_ssl": False,
            "timeout": 10
        }
    
    def _load_config(self):
        """Charge la configuration"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    self.config.update(loaded)
                print_success("Configuration domain fronting chargée")
            except Exception as e:
                print_warning(f"Erreur chargement config: {e}")
    
    def _save_config(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde config: {e}")
    
    def _load_domains(self):
        """Charge les domaines personnalisés"""
        if os.path.exists(self.domains_file):
            try:
                with open(self.domains_file, 'r') as f:
                    data = json.load(f)
                    if "front_domains" in data:
                        for provider, domains in data["front_domains"].items():
                            if provider in self.front_domains:
                                self.front_domains[provider].extend(domains)
                    if "target_domains" in data:
                        self.target_domains.extend(data["target_domains"])
                print_success("Domaines chargés")
            except Exception as e:
                print_warning(f"Erreur chargement domaines: {e}")
    
    def _save_domains(self):
        """Sauvegarde les domaines personnalisés"""
        try:
            data = {
                "front_domains": self.front_domains,
                "target_domains": self.target_domains
            }
            with open(self.domains_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde domaines: {e}")
    
    def _check_cloudfront(self, host: str) -> bool:
        """Vérifie si un hôte est sur CloudFront"""
        return "cloudfront.net" in host or "cloudfront.com" in host
    
    def _check_azure(self, host: str) -> bool:
        """Vérifie si un hôte est sur Azure CDN"""
        return any(d in host for d in ["azureedge.net", "azurefd.net", "trafficmanager.net"])
    
    def _check_akamai(self, host: str) -> bool:
        """Vérifie si un hôte est sur Akamai"""
        return any(d in host for d in ["akamaized.net", "akamaihd.net", "edgesuite.net"])
    
    def _check_cloudflare(self, host: str) -> bool:
        """Vérifie si un hôte est sur CloudFlare"""
        return any(d in host for d in ["cloudflare.com", "cloudflare.net"])
    
    def _check_fastly(self, host: str) -> bool:
        """Vérifie si un hôte est sur Fastly"""
        return any(d in host for d in ["fastly.net", "fastlylb.net"])
    
    def detect_cdn(self, host: str) -> Optional[str]:
        """
        Détecte le CDN utilisé par un hôte
        
        Args:
            host: Nom d'hôte
            
        Returns:
            Optional[str]: Nom du CDN ou None
        """
        for provider, checker_func in [
            ("cloudfront", self._check_cloudfront),
            ("azure", self._check_azure),
            ("akamai", self._check_akamai),
            ("cloudflare", self._check_cloudflare),
            ("fastly", self._check_fastly)
        ]:
            if checker_func(host):
                return provider
        return None
    
    def test_fronting(self,
                     front_domain: str,
                     target_domain: str,
                     provider: Optional[str] = None,
                     port: int = 443,
                     path: str = "/") -> Dict[str, Any]:
        """
        Teste si le domain fronting fonctionne
        
        Args:
            front_domain: Domaine front-end (CDN)
            target_domain: Domaine cible (back-end)
            provider: Fournisseur CDN (optionnel)
            port: Port (443 pour HTTPS)
            path: Chemin de la requête
            
        Returns:
            Dict[str, Any]: Résultat du test
        """
        result = {
            "front_domain": front_domain,
            "target_domain": target_domain,
            "port": port,
            "path": path,
            "success": False,
            "status_code": None,
            "response_time": None,
            "headers": {},
            "error": None
        }
        
        print_info(f"Test de fronting: {front_domain} -> {target_domain}")
        
        # Détecter le CDN si non fourni
        if provider is None:
            provider = self.detect_cdn(front_domain)
        
        # Construire les en-têtes
        headers = self.config["custom_headers"].copy()
        headers["Host"] = target_domain
        
        # URL
        url = f"https://{front_domain}{path}"
        
        try:
            start_time = time.time()
            
            # Configuration SSL
            session = requests.Session()
            session.verify = self.config["verify_ssl"]
            
            # Désactiver la vérification SNI si nécessaire
            if not self.config["use_sni"]:
                # Configuration SSL personnalisée
                class CustomHTTPAdapter(requests.adapters.HTTPAdapter):
                    def init_poolmanager(self, *args, **kwargs):
                        kwargs['ssl_version'] = ssl.PROTOCOL_TLS
                        kwargs['server_hostname'] = front_domain
                        return super().init_poolmanager(*args, **kwargs)
                
                session.mount('https://', CustomHTTPAdapter())
            
            # Effectuer la requête
            response = session.get(
                url,
                headers=headers,
                timeout=self.config["timeout"],
                allow_redirects=False
            )
            
            end_time = time.time()
            
            result["success"] = True
            result["status_code"] = response.status_code
            result["response_time"] = end_time - start_time
            result["headers"] = dict(response.headers)
            
            if response.status_code == 200:
                print_success(f"Fronting réussi! ({response.status_code})")
            else:
                print_warning(f"Fronting partiel ({response.status_code})")
            
            with self.lock:
                self.stats["successful_connections"] += 1
            
        except requests.exceptions.SSLError as e:
            result["error"] = f"SSL Error: {e}"
            print_error(f"Erreur SSL: {e}")
            with self.lock:
                self.stats["failed_connections"] += 1
        
        except requests.exceptions.Timeout:
            result["error"] = "Timeout"
            print_error("Timeout")
            with self.lock:
                self.stats["failed_connections"] += 1
        
        except Exception as e:
            result["error"] = str(e)
            print_error(f"Erreur: {e}")
            with self.lock:
                self.stats["failed_connections"] += 1
        
        return result
    
    def find_working_front(self,
                          target_domain: str,
                          provider: Optional[str] = None,
                          max_attempts: int = 10) -> Optional[Dict]:
        """
        Trouve un fronting fonctionnel
        
        Args:
            target_domain: Domaine cible
            provider: Fournisseur CDN spécifique
            max_attempts: Nombre maximal de tentatives
            
        Returns:
            Optional[Dict]: Configuration fonctionnelle
        """
        print_info(f"Recherche de fronting pour {target_domain}...")
        
        providers = [provider] if provider else list(self.front_domains.keys())
        attempts = 0
        
        for prov in providers:
            for front_domain in self.front_domains.get(prov, []):
                if attempts >= max_attempts:
                    break
                
                result = self.test_fronting(front_domain, target_domain, prov)
                attempts += 1
                
                if result["success"] and result["status_code"] == 200:
                    config = {
                        "provider": prov,
                        "front_domain": front_domain,
                        "target_domain": target_domain,
                        "port": result["port"],
                        "path": result["path"],
                        "headers": {"Host": target_domain}
                    }
                    
                    with self.lock:
                        self.active_fronts.append(config)
                        self.stats["total_fronts"] += 1
                    
                    print_success(f"Fronting fonctionnel trouvé: {front_domain}")
                    return config
            
            if attempts >= max_attempts:
                break
        
        print_error("Aucun fronting fonctionnel trouvé")
        return None
    
    def start_rotation(self, interval: Optional[int] = None):
        """
        Démarre la rotation automatique des frontings
        
        Args:
            interval: Intervalle de rotation en secondes
        """
        if self.rotation_running:
            print_warning("Rotation déjà active")
            return
        
        if interval:
            self.config["rotation_interval"] = interval
        
        self.rotation_running = True
        self.rotation_thread = threading.Thread(target=self._rotation_worker)
        self.rotation_thread.daemon = True
        self.rotation_thread.start()
        
        print_success(f"Rotation automatique activée (intervalle: {self.config['rotation_interval']}s)")
    
    def stop_rotation(self):
        """Arrête la rotation automatique"""
        self.rotation_running = False
        if self.rotation_thread:
            self.rotation_thread.join(timeout=2)
        print_success("Rotation désactivée")
    
    def _rotation_worker(self):
        """Travailleur pour la rotation automatique"""
        while self.rotation_running:
            time.sleep(self.config["rotation_interval"])
            
            if self.active_fronts and self.config["auto_rotate"]:
                # Choisir un nouveau fronting
                target = self.config.get("target_domain", "www.google.com")
                new_front = self.find_working_front(target)
                
                if new_front:
                    with self.lock:
                        self.config.update(new_front)
                        self.stats["rotations"] += 1
                    
                    print_info(f"Rotation vers {new_front['front_domain']}")
    
    def build_request(self,
                     front_config: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Construit une requête avec domain fronting
        
        Args:
            front_config: Configuration de fronting (utilise la config courante si None)
            
        Returns:
            Dict[str, Any]: Configuration de requête
        """
        config = front_config or self.config
        
        headers = config.get("custom_headers", self.config["custom_headers"]).copy()
        headers["Host"] = config.get("target_domain", self.config["target_domain"])
        
        request = {
            "url": f"https://{config.get('front_domain', '')}{config.get('path', '/')}",
            "method": config.get("method", "GET"),
            "headers": headers,
            "verify": config.get("verify_ssl", False),
            "timeout": config.get("timeout", 10)
        }
        
        return request
    
    def add_front_domain(self, provider: str, domain: str):
        """
        Ajoute un domaine front-end
        
        Args:
            provider: Fournisseur CDN
            domain: Domaine à ajouter
        """
        if provider not in self.front_domains:
            self.front_domains[provider] = []
        
        if domain not in self.front_domains[provider]:
            self.front_domains[provider].append(domain)
            self._save_domains()
            print_success(f"Domaine {domain} ajouté à {provider}")
    
    def add_target_domain(self, domain: str):
        """
        Ajoute un domaine cible
        
        Args:
            domain: Domaine à ajouter
        """
        if domain not in self.target_domains:
            self.target_domains.append(domain)
            self._save_domains()
            print_success(f"Domaine cible {domain} ajouté")
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        return self.stats.copy()
    
    def display_status(self):
        """Affiche le statut détaillé"""
        print_info("""
╔═══════════════════════════════════════════════╗
║              DOMAIN FRONTING                  ║
╠═══════════════════════════════════════════════╣""")
        
        print_info(f"  CDN Provider: {self.config.get('cdn_provider', 'N/A')}")
        print_info(f"  Front Domain: {self.config.get('front_domain', 'N/A')}")
        print_info(f"  Target Domain: {self.config.get('target_domain', 'N/A')}")
        print_info(f"  Auto-rotation: {'✅' if self.config.get('auto_rotate') else '❌'}")
        print_info(f"  Rotation interval: {self.config.get('rotation_interval', 300)}s")
        
        print_info("╠═══════════════════════════════════════════════╣")
        print_info(f"  Fronts actifs: {len(self.active_fronts)}")
        print_info(f"  Statistiques:")
        print_info(f"    Total fronts: {self.stats['total_fronts']}")
        print_info(f"    Connexions réussies: {self.stats['successful_connections']}")
        print_info(f"    Connexions échouées: {self.stats['failed_connections']}")
        print_info(f"    Rotations: {self.stats['rotations']}")
        
        print_info("╚═══════════════════════════════════════════════╝")
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║              DOMAIN FRONTING                  ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Tester un fronting                       ║
║  [2] Trouver un fronting fonctionnel          ║
║  [3] Activer rotation automatique             ║
║  [4] Désactiver rotation                      ║
║  [5] Ajouter un domaine front-end             ║
║  [6] Ajouter un domaine cible                 ║
║  [7] Voir configuration                       ║
║  [8] Voir statistiques                        ║
║  [9] Détecter CDN d'un domaine                ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            front = input("Domaine front-end: ").strip()
            target = input("Domaine cible: ").strip()
            self.test_fronting(front, target)
        
        elif choice == "2":
            target = input("Domaine cible: ").strip() or "www.google.com"
            provider = input("Fournisseur CDN (optionnel): ").strip() or None
            self.find_working_front(target, provider)
        
        elif choice == "3":
            interval = input("Intervalle (s) [300]: ").strip() or "300"
            self.config["auto_rotate"] = True
            self.start_rotation(int(interval))
        
        elif choice == "4":
            self.config["auto_rotate"] = False
            self.stop_rotation()
        
        elif choice == "5":
            provider = input("Fournisseur: ").strip()
            domain = input("Domaine: ").strip()
            self.add_front_domain(provider, domain)
        
        elif choice == "6":
            domain = input("Domaine: ").strip()
            self.add_target_domain(domain)
        
        elif choice == "7":
            print_info("\nConfiguration:")
            for key, value in self.config.items():
                print(f"  {key}: {value}")
        
        elif choice == "8":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        elif choice == "9":
            domain = input("Domaine: ").strip()
            provider = self.detect_cdn(domain)
            if provider:
                print_success(f"CDN détecté: {provider}")
            else:
                print_warning("CDN non détecté")


# Point d'entrée pour test
if __name__ == "__main__":
    fronting = DomainFronting()
    fronting.display_menu()