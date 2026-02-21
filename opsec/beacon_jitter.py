#!/usr/bin/env python3
# Korex - Beacon Jitter Manager
# Gestion des intervalles de beaconing avec jitter

import os
import sys
import json
import time
import random
import threading
import hashlib
from typing import Dict, List, Optional, Tuple, Any, Callable
from datetime import datetime, timedelta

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

class BeaconJitter:
    """
    Gestionnaire de jitter pour beaconing
    - Intervalles aléatoires
    - Plusieurs stratégies de jitter
    - Évitement de patterns détectables
    """
    
    def __init__(self):
        """Initialise le gestionnaire de jitter"""
        self.name = "Beacon Jitter"
        self.description = "Gestion des intervalles de beaconing"
        
        # Configuration
        self.config_dir = "/etc/korex/beacon"
        self.data_dir = "/usr/share/korex/data/beacon"
        self.config_file = f"{self.config_dir}/jitter_config.json"
        
        # Stratégies disponibles
        self.strategies = {
            "uniform": self._uniform_jitter,
            "gaussian": self._gaussian_jitter,
            "exponential": self._exponential_jitter,
            "random_walk": self._random_walk_jitter,
            "adaptive": self._adaptive_jitter
        }
        
        # Paramètres par défaut
        self.default_config = {
            "base_interval": 60,        # Intervalle de base en secondes
            "jitter_percent": 20,        # Pourcentage de jitter
            "strategy": "uniform",        # Stratégie par défaut
            "min_interval": 10,           # Intervalle minimum
            "max_interval": 3600,         # Intervalle maximum
            "adaptive_factor": 0.1,       # Facteur d'adaptation
            "history_size": 100,          # Taille de l'historique
            "avoid_patterns": True        # Éviter les patterns
        }
        
        self.config = self.default_config.copy()
        
        # État
        self.beacons = {}  # ID -> informations
        self.history = []   # Historique des beaconings
        self.last_beacon = {}
        self.next_beacon = {}
        
        # Statistiques
        self.stats = {
            "total_beacons": 0,
            "total_jitter_seconds": 0,
            "average_interval": 0,
            "min_interval_observed": float('inf'),
            "max_interval_observed": 0,
            "patterns_detected": 0
        }
        
        # Verrou pour thread-safety
        self.lock = threading.Lock()
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        
        # Charger la configuration
        self._load_config()
    
    def _load_config(self):
        """Charge la configuration depuis le fichier"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    self.config.update(loaded)
                print_success("Configuration jitter chargée")
            except Exception as e:
                print_warning(f"Erreur chargement config: {e}")
    
    def _save_config(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde config: {e}")
    
    def _uniform_jitter(self, base: float, percent: float) -> float:
        """
        Jitter uniforme (distribution linéaire)
        
        Args:
            base: Intervalle de base
            percent: Pourcentage de jitter
            
        Returns:
            float: Intervalle avec jitter
        """
        jitter_range = base * (percent / 100)
        return base + random.uniform(-jitter_range, jitter_range)
    
    def _gaussian_jitter(self, base: float, percent: float) -> float:
        """
        Jitter gaussien (distribution normale)
        
        Args:
            base: Intervalle de base
            percent: Pourcentage de jitter
            
        Returns:
            float: Intervalle avec jitter
        """
        std_dev = base * (percent / 100) / 2
        jitter = random.gauss(0, std_dev)
        return max(1, base + jitter)
    
    def _exponential_jitter(self, base: float, percent: float) -> float:
        """
        Jitter exponentiel (augmentation progressive)
        
        Args:
            base: Intervalle de base
            percent: Pourcentage de jitter
            
        Returns:
            float: Intervalle avec jitter
        """
        lambda_param = 1.0 / base
        jitter = random.expovariate(lambda_param)
        return min(base * 2, base + jitter * base * (percent/100))
    
    def _random_walk_jitter(self, base: float, percent: float) -> float:
        """
        Jitter par marche aléatoire
        """
        if not hasattr(self, '_walk_state'):
            self._walk_state = base
        
        step = base * (percent / 100) * (random.random() - 0.5)
        self._walk_state += step
        
        # Limiter la marche
        min_val = base * (1 - percent/100)
        max_val = base * (1 + percent/100)
        self._walk_state = max(min_val, min(max_val, self._walk_state))
        
        return self._walk_state
    
    def _adaptive_jitter(self, base: float, percent: float) -> float:
        """
        Jitter adaptatif basé sur l'historique
        """
        if len(self.history) < 10:
            return self._uniform_jitter(base, percent)
        
        # Analyser les derniers intervalles
        recent = self.history[-10:]
        avg_recent = sum(recent) / len(recent)
        std_recent = (sum((x - avg_recent) ** 2 for x in recent) / len(recent)) ** 0.5
        
        # Adapter le jitter
        if std_recent < base * 0.05:  # Trop régulier
            percent *= 1.5  # Augmenter le jitter
        
        jitter = self._uniform_jitter(base, percent)
        
        # Éviter les patterns
        if self.config["avoid_patterns"] and len(self.history) > 5:
            # Vérifier si le nouvel intervalle crée un pattern
            pattern_detected = self._check_pattern(list(self.history[-5:]) + [jitter])
            if pattern_detected:
                self.stats["patterns_detected"] += 1
                # Ajuster pour casser le pattern
                jitter += random.uniform(-base*0.1, base*0.1)
        
        return jitter
    
    def _check_pattern(self, intervals: List[float]) -> bool:
        """
        Vérifie si une séquence d'intervalles forme un pattern détectable
        
        Args:
            intervals: Liste des intervalles
            
        Returns:
            bool: True si pattern détecté
        """
        if len(intervals) < 3:
            return False
        
        # Vérifier la régularité
        diffs = [intervals[i+1] - intervals[i] for i in range(len(intervals)-1)]
        
        if all(abs(d - diffs[0]) < 0.1 for d in diffs):
            return True  # Intervalles trop réguliers
        
        # Vérifier les répétitions
        if len(set(round(i, 1) for i in intervals)) < len(intervals) / 2:
            return True  # Trop de répétitions
        
        return False
    
    def calculate_next_interval(self,
                               beacon_id: str,
                               base_interval: Optional[float] = None,
                               strategy: Optional[str] = None) -> float:
        """
        Calcule le prochain intervalle avec jitter
        
        Args:
            beacon_id: ID du beacon
            base_interval: Intervalle de base (optionnel)
            strategy: Stratégie à utiliser (optionnel)
            
        Returns:
            float: Prochain intervalle en secondes
        """
        with self.lock:
            if base_interval is None:
                base_interval = self.config["base_interval"]
            
            if strategy is None:
                strategy = self.config["strategy"]
            
            # Obtenir la fonction de jitter
            jitter_func = self.strategies.get(strategy, self._uniform_jitter)
            
            # Calculer l'intervalle
            interval = jitter_func(base_interval, self.config["jitter_percent"])
            
            # Appliquer les limites
            interval = max(self.config["min_interval"], interval)
            interval = min(self.config["max_interval"], interval)
            
            # Mettre à jour l'état
            if beacon_id not in self.beacons:
                self.beacons[beacon_id] = {
                    "id": beacon_id,
                    "created": get_timestamp(),
                    "total_beacons": 0,
                    "intervals": []
                }
            
            beacon = self.beacons[beacon_id]
            beacon["intervals"].append(interval)
            beacon["total_beacons"] += 1
            
            # Mettre à jour l'historique global
            self.history.append(interval)
            if len(self.history) > self.config["history_size"]:
                self.history = self.history[-self.config["history_size"]:]
            
            # Mettre à jour les statistiques
            self.stats["total_beacons"] += 1
            self.stats["total_jitter_seconds"] += interval - base_interval
            self.stats["average_interval"] = sum(self.history) / len(self.history)
            self.stats["min_interval_observed"] = min(self.stats["min_interval_observed"], interval)
            self.stats["max_interval_observed"] = max(self.stats["max_interval_observed"], interval)
            
            # Enregistrer le dernier beacon
            now = time.time()
            self.last_beacon[beacon_id] = now
            self.next_beacon[beacon_id] = now + interval
            
            return interval
    
    def get_next_beacon_time(self, beacon_id: str) -> Optional[float]:
        """
        Retourne le timestamp du prochain beacon
        
        Args:
            beacon_id: ID du beacon
            
        Returns:
            Optional[float]: Timestamp du prochain beacon
        """
        return self.next_beacon.get(beacon_id)
    
    def get_sleep_time(self, beacon_id: str) -> float:
        """
        Retourne le temps d'attente avant le prochain beacon
        
        Args:
            beacon_id: ID du beacon
            
        Returns:
            float: Temps d'attente en secondes
        """
        next_time = self.get_next_beacon_time(beacon_id)
        if next_time is None:
            return 0
        
        sleep_time = next_time - time.time()
        return max(0, sleep_time)
    
    def beacon_arrived(self, beacon_id: str):
        """
        Notifie l'arrivée d'un beacon
        
        Args:
            beacon_id: ID du beacon
        """
        with self.lock:
            now = time.time()
            if beacon_id in self.last_beacon:
                actual_interval = now - self.last_beacon[beacon_id]
                if beacon_id in self.beacons:
                    self.beacons[beacon_id]["last_interval"] = actual_interval
            
            self.last_beacon[beacon_id] = now
    
    def get_beacon_info(self, beacon_id: str) -> Optional[Dict]:
        """
        Retourne les informations d'un beacon
        
        Args:
            beacon_id: ID du beacon
            
        Returns:
            Optional[Dict]: Informations du beacon
        """
        return self.beacons.get(beacon_id)
    
    def generate_beacon_schedule(self,
                                beacon_id: str,
                                duration: int = 3600,
                                base_interval: Optional[float] = None) -> List[float]:
        """
        Génère un planning de beaconing sur une durée
        
        Args:
            beacon_id: ID du beacon
            duration: Durée totale en secondes
            base_interval: Intervalle de base
            
        Returns:
            List[float]: Liste des intervalles
        """
        schedule = []
        total = 0
        
        while total < duration:
            interval = self.calculate_next_interval(beacon_id, base_interval)
            schedule.append(interval)
            total += interval
        
        return schedule
    
    def set_config(self, **kwargs):
        """
        Modifie la configuration
        
        Args:
            **kwargs: Paramètres à modifier
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.config:
                    self.config[key] = value
            
            self._save_config()
            print_success("Configuration mise à jour")
    
    def get_config(self) -> Dict:
        """Retourne la configuration actuelle"""
        return self.config.copy()
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        return self.stats.copy()
    
    def reset_stats(self):
        """Réinitialise les statistiques"""
        with self.lock:
            self.stats = {
                "total_beacons": 0,
                "total_jitter_seconds": 0,
                "average_interval": 0,
                "min_interval_observed": float('inf'),
                "max_interval_observed": 0,
                "patterns_detected": 0
            }
            self.history = []
            print_success("Statistiques réinitialisées")
    
    def display_status(self):
        """Affiche le statut détaillé"""
        print_info("""
╔═══════════════════════════════════════════════╗
║               BEACON JITTER                   ║
╠═══════════════════════════════════════════════╣""")
        
        print_info(f"  Stratégie: {self.config['strategy']}")
        print_info(f"  Intervalle de base: {self.config['base_interval']}s")
        print_info(f"  Jitter: {self.config['jitter_percent']}%")
        print_info(f"  Beacons actifs: {len(self.beacons)}")
        print_info(f"  Prochains beacons: {len([b for b in self.next_beacon if self.next_beacon[b] > time.time()])}")
        
        print_info("╠═══════════════════════════════════════════════╣")
        print_info(f"  Statistiques:")
        print_info(f"    Total beacons: {self.stats['total_beacons']}")
        print_info(f"    Intervalle moyen: {self.stats['average_interval']:.1f}s")
        print_info(f"    Min/Max: {self.stats['min_interval_observed']:.0f}/{self.stats['max_interval_observed']:.0f}s")
        print_info(f"    Patterns évités: {self.stats['patterns_detected']}")
        
        print_info("╚═══════════════════════════════════════════════╝")
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║               BEACON JITTER                   ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Générer prochain intervalle              ║
║  [2] Générer planning                         ║
║  [3] Voir informations beacon                 ║
║  [4] Modifier configuration                   ║
║  [5] Voir configuration                       ║
║  [6] Statistiques                             ║
║  [7] Réinitialiser statistiques               ║
║  [8] Tester les stratégies                    ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            beacon_id = input("ID du beacon: ").strip() or random_string(6)
            interval = self.calculate_next_interval(beacon_id)
            print_info(f"Prochain intervalle: {interval:.1f}s")
        
        elif choice == "2":
            beacon_id = input("ID du beacon: ").strip() or random_string(6)
            duration = int(input("Durée (s) [3600]: ").strip() or "3600")
            schedule = self.generate_beacon_schedule(beacon_id, duration)
            print_info(f"Planning ({len(schedule)} beacons):")
            for i, interval in enumerate(schedule[:10], 1):
                print(f"  {i}: {interval:.1f}s")
            if len(schedule) > 10:
                print(f"  ... et {len(schedule)-10} autres")
        
        elif choice == "3":
            beacon_id = input("ID du beacon: ").strip()
            info = self.get_beacon_info(beacon_id)
            if info:
                print_info(f"Informations beacon {beacon_id}:")
                for key, value in info.items():
                    print(f"  {key}: {value}")
            else:
                print_error("Beacon non trouvé")
        
        elif choice == "4":
            print_info("Configuration actuelle:")
            for key, value in self.config.items():
                print(f"  {key}: {value}")
            
            strategy = input(f"Stratégie [{self.config['strategy']}]: ").strip()
            if strategy and strategy in self.strategies:
                self.config['strategy'] = strategy
            
            base = input(f"Intervalle de base [{self.config['base_interval']}]: ").strip()
            if base:
                self.config['base_interval'] = int(base)
            
            jitter = input(f"Jitter % [{self.config['jitter_percent']}]: ").strip()
            if jitter:
                self.config['jitter_percent'] = int(jitter)
            
            self._save_config()
            print_success("Configuration mise à jour")
        
        elif choice == "5":
            config = self.get_config()
            print_info("\nConfiguration:")
            for key, value in config.items():
                print(f"  {key}: {value}")
        
        elif choice == "6":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        elif choice == "7":
            self.reset_stats()
        
        elif choice == "8":
            print_info("Test des stratégies de jitter:")
            base = int(input("Intervalle de base [60]: ").strip() or "60")
            percent = int(input("Jitter % [20]: ").strip() or "20")
            
            for name, func in self.strategies.items():
                values = [func(base, percent) for _ in range(20)]
                avg = sum(values) / len(values)
                std = (sum((v - avg) ** 2 for v in values) / len(values)) ** 0.5
                print(f"  {name}: moyenne={avg:.1f}s, écart-type={std:.1f}s")


# Point d'entrée pour test
if __name__ == "__main__":
    jitter = BeaconJitter()
    jitter.display_menu()