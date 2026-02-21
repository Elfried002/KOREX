#!/usr/bin/env python3
# Korex - Key Rotation Manager
# Version avec import conditionnel de schedule

import os
import sys
import json
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Callable

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp, ensure_dir, random_string
    from opsec.encryption import EncryptionManager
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

# Import conditionnel de schedule
try:
    import schedule
    SCHEDULE_AVAILABLE = True
except ImportError:
    SCHEDULE_AVAILABLE = False
    schedule = None
    print_warning("Module 'schedule' non installé. Rotation automatique désactivée.")

class KeyRotation:
    """
    Gestionnaire de rotation des clés
    - Rotation automatique des clés de chiffrement
    - Gestion des versions de clés
    - Révocation des anciennes clés
    - Planification des rotations
    """
    
    def __init__(self, encryption_manager: Optional[EncryptionManager] = None):
        """
        Initialise le gestionnaire de rotation
        
        Args:
            encryption_manager: Gestionnaire de chiffrement existant
        """
        self.name = "Key Rotation"
        self.description = "Gestion de la rotation automatique des clés"
        
        # Gestionnaire de chiffrement
        self.encryption = encryption_manager or EncryptionManager()
        
        # Configuration
        self.config_dir = "/etc/korex/keyrotation"
        self.data_dir = "/usr/share/korex/data/keyrotation"
        self.config_file = f"{self.config_dir}/rotation_config.json"
        self.registry_file = f"{self.data_dir}/key_registry.json"
        
        # Configuration par défaut
        self.default_config = {
            "enabled": False,
            "rotation_interval": 86400,  # 24 heures en secondes
            "key_lifetime": 604800,      # 7 jours
            "grace_period": 3600,         # 1 heure
            "max_keys_per_type": 10,
            "auto_revoke": True,
            "notify_before": 3600,        # Notification 1h avant
            "schedule_time": "03:00",     # Rotation à 3h du matin
            "key_types": ["symmetric", "asymmetric"]
        }
        
        self.config = self.default_config.copy()
        
        # Registre des clés
        self.key_registry = {
            "symmetric": [],
            "asymmetric": {
                "private": [],
                "public": []
            },
            "revoked": []
        }
        
        # Statistiques
        self.stats = {
            "total_rotations": 0,
            "keys_rotated": 0,
            "keys_revoked": 0,
            "last_rotation": None,
            "next_rotation": None
        }
        
        # Thread de rotation
        self.rotation_thread = None
        self.rotation_running = False
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        
        # Charger la configuration et le registre
        self._load_config()
        self._load_registry()
    
    def _load_config(self):
        """Charge la configuration"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    self.config.update(loaded)
                print_success("Configuration rotation chargée")
            except Exception as e:
                print_warning(f"Erreur chargement config: {e}")
    
    def _save_config(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde config: {e}")
    
    def _load_registry(self):
        """Charge le registre des clés"""
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r') as f:
                    self.key_registry = json.load(f)
                print_success("Registre des clés chargé")
            except Exception as e:
                print_warning(f"Erreur chargement registre: {e}")
    
    def _save_registry(self):
        """Sauvegarde le registre des clés"""
        try:
            with open(self.registry_file, 'w') as f:
                json.dump(self.key_registry, f, indent=2, default=str)
        except Exception as e:
            print_error(f"Erreur sauvegarde registre: {e}")
    
    def register_key(self, key_id: str, key_type: str, metadata: Optional[Dict] = None):
        """
        Enregistre une clé dans le registre
        
        Args:
            key_id: Identifiant de la clé
            key_type: Type de clé (symmetric, private, public)
            metadata: Métadonnées supplémentaires
        """
        now = datetime.now()
        
        entry = {
            "key_id": key_id,
            "created_at": now.isoformat(),
            "last_used": None,
            "expires_at": (now + timedelta(seconds=self.config["key_lifetime"])).isoformat(),
            "status": "active",
            "metadata": metadata or {}
        }
        
        if key_type == "symmetric":
            self.key_registry["symmetric"].append(entry)
        elif key_type == "private":
            self.key_registry["asymmetric"]["private"].append(entry)
        elif key_type == "public":
            self.key_registry["asymmetric"]["public"].append(entry)
        
        self._save_registry()
        print_info(f"Clé {key_id} enregistrée (expire le {entry['expires_at']})")
    
    def rotate_key(self, key_id: str, key_type: str) -> Optional[str]:
        """
        Effectue la rotation d'une clé
        
        Args:
            key_id: Identifiant de la clé à remplacer
            key_type: Type de clé
            
        Returns:
            Optional[str]: Identifiant de la nouvelle clé
        """
        print_info(f"Rotation de la clé {key_id}...")
        
        # Générer une nouvelle clé
        new_key_id = None
        
        if key_type == "symmetric":
            new_key_id = self.encryption.generate_symmetric_key()
        elif key_type in ["private", "public"]:
            base_id = key_id.split('_')[-1] if '_' in key_id else key_id
            priv_id, pub_id = self.encryption.generate_asymmetric_keypair(base_id)
            new_key_id = priv_id if key_type == "private" else pub_id
        
        if new_key_id:
            # Marquer l'ancienne clé comme remplacée
            self.revoke_key(key_id, reason="rotated", replacement=new_key_id)
            
            # Enregistrer la nouvelle clé
            self.register_key(new_key_id, key_type, {"replaces": key_id})
            
            self.stats["keys_rotated"] += 1
            print_success(f"Clé {key_id} remplacée par {new_key_id}")
            
            return new_key_id
        
        return None
    
    def revoke_key(self, key_id: str, reason: str = "expired", replacement: Optional[str] = None):
        """
        Révoque une clé
        
        Args:
            key_id: Identifiant de la clé
            reason: Raison de la révocation
            replacement: Clé de remplacement (optionnelle)
        """
        # Chercher la clé dans tous les registres
        for reg_type in ["symmetric", "private", "public"]:
            if reg_type == "symmetric":
                registry = self.key_registry["symmetric"]
            else:
                registry = self.key_registry["asymmetric"][reg_type]
            
            for entry in registry:
                if entry["key_id"] == key_id:
                    entry["status"] = "revoked"
                    entry["revoked_at"] = datetime.now().isoformat()
                    entry["revoke_reason"] = reason
                    if replacement:
                        entry["replaced_by"] = replacement
                    
                    # Déplacer vers les révoquées
                    self.key_registry["revoked"].append(entry)
                    registry.remove(entry)
                    
                    self.stats["keys_revoked"] += 1
                    print_info(f"Clé {key_id} révoquée: {reason}")
                    self._save_registry()
                    return
        
        print_warning(f"Clé {key_id} non trouvée dans le registre")
    
    def cleanup_expired_keys(self):
        """Nettoie les clés expirées"""
        now = datetime.now()
        expired_count = 0
        
        for reg_type in ["symmetric", "private", "public"]:
            if reg_type == "symmetric":
                registry = self.key_registry["symmetric"]
            else:
                registry = self.key_registry["asymmetric"][reg_type]
            
            for entry in registry[:]:  # Copie pour modification
                expires_at = datetime.fromisoformat(entry["expires_at"])
                if expires_at < now:
                    self.revoke_key(entry["key_id"], reason="expired")
                    expired_count += 1
        
        if expired_count > 0:
            print_info(f"{expired_count} clés expirées nettoyées")
    
    def get_active_keys(self) -> Dict:
        """Retourne les clés actives"""
        active = {
            "symmetric": [],
            "private": [],
            "public": []
        }
        
        for entry in self.key_registry["symmetric"]:
            if entry["status"] == "active":
                active["symmetric"].append(entry)
        
        for entry in self.key_registry["asymmetric"]["private"]:
            if entry["status"] == "active":
                active["private"].append(entry)
        
        for entry in self.key_registry["asymmetric"]["public"]:
            if entry["status"] == "active":
                active["public"].append(entry)
        
        return active
    
    def get_expiring_keys(self, hours: int = 24) -> List[Dict]:
        """
        Retourne les clés qui expirent bientôt
        
        Args:
            hours: Nombre d'heures avant expiration
            
        Returns:
            List[Dict]: Clés proches de l'expiration
        """
        threshold = datetime.now() + timedelta(hours=hours)
        expiring = []
        
        for reg_type in ["symmetric", "private", "public"]:
            if reg_type == "symmetric":
                registry = self.key_registry["symmetric"]
            else:
                registry = self.key_registry["asymmetric"][reg_type]
            
            for entry in registry:
                if entry["status"] != "active":
                    continue
                
                expires_at = datetime.fromisoformat(entry["expires_at"])
                if expires_at <= threshold:
                    expiring.append(entry)
        
        return expiring
    
    def rotate_all_symmetric(self) -> int:
        """
        Effectue la rotation de toutes les clés symétriques
        
        Returns:
            int: Nombre de clés rotatées
        """
        count = 0
        active = self.get_active_keys()
        
        for key_entry in active["symmetric"]:
            new_key = self.rotate_key(key_entry["key_id"], "symmetric")
            if new_key:
                count += 1
        
        return count
    
    def rotate_all_asymmetric(self) -> Tuple[int, int]:
        """
        Effectue la rotation de toutes les paires de clés asymétriques
        
        Returns:
            Tuple[int, int]: (privées rotatées, publiques rotatées)
        """
        priv_count = 0
        pub_count = 0
        
        active = self.get_active_keys()
        
        # Note: Les clés asymétriques sont liées, on ne peut pas les
        # faire tourner indépendamment sans casser le chiffrement
        # Cette fonction est un placeholder pour une implémentation future
        
        return priv_count, pub_count
    
    def start_rotation_service(self):
        """Démarre le service de rotation automatique"""
        if not SCHEDULE_AVAILABLE:
            print_error("Module 'schedule' non installé. Rotation automatique impossible.")
            print_info("Installation: pip install schedule")
            return
        
        if self.rotation_running:
            print_warning("Service de rotation déjà en cours")
            return
        
        if not self.config["enabled"]:
            print_warning("Rotation automatique désactivée dans la configuration")
            return
        
        self.rotation_running = True
        self.rotation_thread = threading.Thread(target=self._rotation_service)
        self.rotation_thread.daemon = True
        self.rotation_thread.start()
        
        # Calculer la prochaine rotation
        self._schedule_next_rotation()
        
        print_success("Service de rotation automatique démarré")
    
    def stop_rotation_service(self):
        """Arrête le service de rotation"""
        self.rotation_running = False
        if self.rotation_thread:
            self.rotation_thread.join(timeout=2)
        print_success("Service de rotation arrêté")
    
    def _rotation_service(self):
        """Service de rotation en arrière-plan"""
        while self.rotation_running:
            now = datetime.now()
            
            # Nettoyer les clés expirées
            self.cleanup_expired_keys()
            
            # Vérifier les clés proches de l'expiration
            expiring = self.get_expiring_keys(1)  # 1 heure
            for key in expiring:
                print_warning(f"Clé {key['key_id']} expire bientôt ({key['expires_at']})")
            
            # Effectuer la rotation si c'est l'heure
            if self.stats["next_rotation"]:
                next_rot = datetime.fromisoformat(self.stats["next_rotation"])
                if now >= next_rot:
                    self.perform_scheduled_rotation()
                    self._schedule_next_rotation()
            
            time.sleep(60)  # Vérifier chaque minute
    
    def _schedule_next_rotation(self):
        """Planifie la prochaine rotation"""
        # Parser l'heure de rotation
        schedule_time = self.config["schedule_time"]
        hour, minute = map(int, schedule_time.split(':'))
        
        now = datetime.now()
        next_rot = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        if next_rot <= now:
            next_rot += timedelta(days=1)
        
        self.stats["next_rotation"] = next_rot.isoformat()
        print_info(f"Prochaine rotation planifiée: {next_rot}")
    
    def perform_scheduled_rotation(self):
        """Effectue la rotation planifiée"""
        print_info("Début de la rotation planifiée...")
        
        count = 0
        
        if "symmetric" in self.config["key_types"]:
            count += self.rotate_all_symmetric()
        
        if "asymmetric" in self.config["key_types"]:
            priv, pub = self.rotate_all_asymmetric()
            count += priv + pub
        
        self.stats["total_rotations"] += 1
        self.stats["last_rotation"] = datetime.now().isoformat()
        
        print_success(f"Rotation planifiée terminée: {count} clés rotatées")
        self._save_registry()
    
    def get_key_history(self, key_id: str) -> List[Dict]:
        """
        Retourne l'historique d'une clé
        
        Args:
            key_id: Identifiant de la clé
            
        Returns:
            List[Dict]: Historique de la clé
        """
        history = []
        
        # Chercher dans le registre
        for reg_type in ["symmetric", "private", "public", "revoked"]:
            if reg_type == "symmetric":
                registry = self.key_registry["symmetric"]
            elif reg_type == "revoked":
                registry = self.key_registry["revoked"]
            else:
                registry = self.key_registry["asymmetric"][reg_type]
            
            for entry in registry:
                if entry["key_id"] == key_id:
                    history.append(entry)
        
        return history
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        active = self.get_active_keys()
        expiring = self.get_expiring_keys()
        
        return {
            **self.stats,
            "active_symmetric": len(active["symmetric"]),
            "active_private": len(active["private"]),
            "active_public": len(active["public"]),
            "expiring_keys": len(expiring),
            "revoked_keys": len(self.key_registry["revoked"]),
            "rotation_enabled": self.config["enabled"],
            "rotation_interval": self.config["rotation_interval"],
            "key_lifetime": self.config["key_lifetime"],
            "schedule_available": SCHEDULE_AVAILABLE
        }
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║              KEY ROTATION                     ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Activer/Désactiver rotation              ║
║  [2] Démarrer service de rotation             ║
║  [3] Arrêter service de rotation              ║
║  [4] Effectuer rotation manuelle              ║
║  [5] Nettoyer clés expirées                   ║
║  [6] Voir les clés actives                    ║
║  [7] Voir les clés expirant bientôt           ║
║  [8] Modifier configuration                   ║
║  [9] Statistiques                             ║
║  [10] Historique d'une clé                    ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            self.config["enabled"] = not self.config["enabled"]
            status = "activée" if self.config["enabled"] else "désactivée"
            print_info(f"Rotation automatique {status}")
            self._save_config()
        
        elif choice == "2":
            self.start_rotation_service()
        
        elif choice == "3":
            self.stop_rotation_service()
        
        elif choice == "4":
            self.perform_scheduled_rotation()
        
        elif choice == "5":
            self.cleanup_expired_keys()
        
        elif choice == "6":
            active = self.get_active_keys()
            print_info("\nClés symétriques actives:")
            for key in active["symmetric"]:
                print(f"  • {key['key_id']} (expire: {key['expires_at']})")
            print_info("\nClés privées actives:")
            for key in active["private"]:
                print(f"  • {key['key_id']}")
            print_info("\nClés publiques actives:")
            for key in active["public"]:
                print(f"  • {key['key_id']}")
        
        elif choice == "7":
            expiring = self.get_expiring_keys()
            print_info(f"\nClés expirant dans les 24h ({len(expiring)}):")
            for key in expiring:
                print(f"  • {key['key_id']} - {key['expires_at']}")
        
        elif choice == "8":
            print_info("Configuration actuelle:")
            for key, value in self.config.items():
                print(f"  {key}: {value}")
            
            interval = input(f"Intervalle rotation (s) [{self.config['rotation_interval']}]: ").strip()
            if interval:
                self.config["rotation_interval"] = int(interval)
            
            lifetime = input(f"Durée de vie clé (s) [{self.config['key_lifetime']}]: ").strip()
            if lifetime:
                self.config["key_lifetime"] = int(lifetime)
            
            schedule_time = input(f"Heure planifiée [{self.config['schedule_time']}]: ").strip()
            if schedule_time:
                self.config["schedule_time"] = schedule_time
            
            self._save_config()
            print_success("Configuration mise à jour")
        
        elif choice == "9":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        elif choice == "10":
            key_id = input("ID de la clé: ").strip()
            history = self.get_key_history(key_id)
            if history:
                print_info(f"\nHistorique de la clé {key_id}:")
                for entry in history:
                    print(json.dumps(entry, indent=2))
            else:
                print_error("Clé non trouvée")


# Point d'entrée pour test
if __name__ == "__main__":
    rotation = KeyRotation()
    rotation.display_menu()