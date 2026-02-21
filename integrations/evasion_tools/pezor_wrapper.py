#!/usr/bin/env python3
# Korex - PEzor Wrapper
# https://github.com/phra/PEzor
# Outil d'obfuscation et de packing de PE

import os
import sys
import json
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
    from utils.helpers import get_timestamp, ensure_dir, random_string, hash_file
    from utils.subprocess_wrapper import safe_subprocess, run_command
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
    def hash_file(f, algo='sha256'): 
        import hashlib
        h = hashlib.sha256()
        with open(f, 'rb') as f:
            h.update(f.read())
        return h.hexdigest()

class PEzorWrapper:
    """
    Wrapper pour PEzor
    Obfuscation et packing de PE (Portable Executables)
    """
    
    def __init__(self):
        """Initialise le wrapper PEzor"""
        self.name = "PEzor"
        self.description = "PE obfuscation et packing"
        
        # Chemins
        self.install_path = "/opt/korex-tools/PEzor"
        self.pezor_script = f"{self.install_path}/PEzor.sh"
        self.config_dir = "/etc/korex/pezor"
        self.data_dir = "/usr/share/korex/data/pezor"
        self.output_dir = f"{self.data_dir}/output"
        self.logs_dir = f"{self.data_dir}/logs"
        
        # État
        self.installed = self.check_installation()
        self.techniques = self._get_available_techniques()
        self.stats = {
            "total_processed": 0,
            "successful": 0,
            "failed": 0,
            "size_reduction": 0
        }
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        ensure_dir(self.output_dir)
        ensure_dir(self.logs_dir)
    
    def _get_available_techniques(self) -> Dict[str, str]:
        """Retourne les techniques disponibles"""
        return {
            "unhook": "Désactive les hooks EDR",
            "antidebug": "Ajoute des anti-debug",
            "sleep": "Obfuscation du sommeil",
            "syscalls": "Utilise des appels système directs",
            "blinding": "Aveugle les EDR",
            "packer": "Compression UPX",
            "cave": "Recherche de code caves",
            "signature": "Signature numérique"
        }
    
    def check_installation(self) -> bool:
        """
        Vérifie si PEzor est installé
        
        Returns:
            bool: True si installé
        """
        if os.path.exists(self.pezor_script) and os.access(self.pezor_script, os.X_OK):
            print_success("PEzor détecté")
            return True
        
        # Chercher dans le PATH
        if shutil.which("PEzor.sh"):
            self.pezor_script = shutil.which("PEzor.sh")
            print_success("PEzor détecté dans le PATH")
            return True
        
        print_warning("PEzor non trouvé")
        return False
    
    def install(self) -> bool:
        """
        Installe PEzor automatiquement
        
        Returns:
            bool: True si installation réussie
        """
        print_info("Installation de PEzor...")
        
        try:
            # Cloner le dépôt
            cmd = f"git clone https://github.com/phra/PEzor.git {self.install_path}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode != 0:
                print_error(f"Git clone échoué: {result.stderr}")
                return False
            
            # Installer les dépendances
            print_info("Installation des dépendances...")
            
            # Paquets système
            deps = ["wine", "wine32", "wine64", "upx", "git", "make"]
            for dep in deps:
                subprocess.run(f"sudo apt install -y {dep}", shell=True)
            
            # Exécuter le script d'installation
            cmd = f"cd {self.install_path} && ./install.sh"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Rendre le script exécutable
                os.chmod(self.pezor_script, 0o755)
                
                self.installed = True
                print_success("PEzor installé avec succès")
                return True
            else:
                print_error(f"Échec installation: {result.stderr}")
                return False
                
        except Exception as e:
            print_error(f"Erreur installation: {e}")
            return False
    
    def obfuscate(self,
                  input_file: str,
                  output_file: Optional[str] = None,
                  techniques: Optional[List[str]] = None,
                  wine: bool = True,
                  verbose: bool = False) -> Optional[str]:
        """
        Obfusque un fichier PE avec PEzor
        
        Args:
            input_file: Fichier PE à obfusquer
            output_file: Fichier de sortie (optionnel)
            techniques: Liste des techniques à appliquer
            wine: Utiliser Wine pour l'exécution
            verbose: Mode verbeux
            
        Returns:
            Optional[str]: Chemin du fichier obfusqué
        """
        if not self.installed:
            print_error("PEzor n'est pas installé")
            return None
        
        if not os.path.exists(input_file):
            print_error(f"Fichier introuvable: {input_file}")
            return None
        
        if not techniques:
            techniques = ["unhook", "antidebug", "sleep=5000"]
        
        if not output_file:
            filename = os.path.basename(input_file)
            name, ext = os.path.splitext(filename)
            output_file = f"{self.output_dir}/{name}_obfuscated_{get_timestamp()}{ext}"
        
        print_info(f"Obfuscation de {input_file}...")
        print_info(f"Techniques: {', '.join(techniques)}")
        
        # Taille originale
        original_size = os.path.getsize(input_file)
        
        try:
            # Construire la commande
            cmd = [self.pezor_script]
            
            # Ajouter les techniques
            for tech in techniques:
                if '=' in tech:
                    t, v = tech.split('=')
                    cmd.append(f"-{t}={v}")
                else:
                    cmd.append(f"-{tech}")
            
            # Options supplémentaires
            if wine:
                cmd.append("--wine")
            
            if verbose:
                cmd.append("--verbose")
            
            cmd.extend(["-o", output_file, input_file])
            
            # Exécuter
            result = safe_subprocess(
                cmd,
                timeout=300,  # 5 minutes max
                capture_output=True
            )
            
            if result.returncode == 0 and os.path.exists(output_file):
                # Taille finale
                final_size = os.path.getsize(output_file)
                reduction = ((original_size - final_size) / original_size) * 100
                
                print_success(f"Fichier obfusqué: {output_file}")
                print_info(f"Taille: {original_size} → {final_size} bytes ({reduction:.1f}% réduction)")
                
                # Mettre à jour les stats
                self.stats["total_processed"] += 1
                self.stats["successful"] += 1
                self.stats["size_reduction"] += reduction
                
                # Sauvegarder les métadonnées
                self._save_metadata(input_file, output_file, techniques, result.stdout)
                
                return output_file
            else:
                print_error(f"Échec obfuscation: {result.stderr}")
                
                self.stats["total_processed"] += 1
                self.stats["failed"] += 1
                
                # Sauvegarder l'erreur
                self._save_error(input_file, techniques, result.stderr)
                
                return None
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            
            self.stats["total_processed"] += 1
            self.stats["failed"] += 1
            
            return None
    
    def _save_metadata(self, input_file: str, output_file: str, 
                       techniques: List[str], output: str):
        """Sauvegarde les métadonnées d'obfuscation"""
        meta_file = f"{self.logs_dir}/obfuscation_{get_timestamp()}.json"
        
        metadata = {
            "timestamp": get_timestamp(),
            "input_file": input_file,
            "input_hash": hash_file(input_file),
            "output_file": output_file,
            "output_hash": hash_file(output_file),
            "input_size": os.path.getsize(input_file),
            "output_size": os.path.getsize(output_file),
            "techniques": techniques,
            "output_preview": output[:500] if output else ""
        }
        
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def _save_error(self, input_file: str, techniques: List[str], error: str):
        """Sauvegarde une erreur d'obfuscation"""
        error_file = f"{self.logs_dir}/error_{get_timestamp()}.log"
        
        with open(error_file, 'w') as f:
            f.write(f"Timestamp: {get_timestamp()}\n")
            f.write(f"Input: {input_file}\n")
            f.write(f"Techniques: {techniques}\n")
            f.write(f"Error: {error}\n")
    
    def obfuscate_with_unhook(self, input_file: str) -> Optional[str]:
        """Applique uniquement la technique unhook"""
        return self.obfuscate(input_file, techniques=["unhook"])
    
    def obfuscate_with_syscalls(self, input_file: str) -> Optional[str]:
        """Applique la technique syscalls"""
        return self.obfuscate(input_file, techniques=["syscalls", "unhook"])
    
    def obfuscate_maximum(self, input_file: str) -> Optional[str]:
        """Applique toutes les techniques"""
        techniques = [
            "unhook",
            "antidebug",
            "sleep=10000",
            "syscalls",
            "blinding",
            "packer"
        ]
        return self.obfuscate(input_file, techniques=techniques)
    
    def batch_obfuscate(self, input_files: List[str], 
                         technique: str = "standard") -> List[str]:
        """
        Obfusque plusieurs fichiers en lot
        
        Args:
            input_files: Liste des fichiers à obfusquer
            technique: standard, unhook, syscalls, maximum
            
        Returns:
            List[str]: Liste des fichiers générés
        """
        results = []
        
        technique_map = {
            "standard": ["unhook", "antidebug"],
            "unhook": ["unhook"],
            "syscalls": ["syscalls", "unhook"],
            "maximum": ["unhook", "antidebug", "sleep=10000", "syscalls", "blinding", "packer"]
        }
        
        techniques = technique_map.get(technique, technique_map["standard"])
        
        print_info(f"Traitement de {len(input_files)} fichiers...")
        
        for i, input_file in enumerate(input_files, 1):
            print_info(f"[{i}/{len(input_files)}] {input_file}")
            result = self.obfuscate(input_file, techniques=techniques)
            if result:
                results.append(result)
        
        print_success(f"{len(results)}/{len(input_files)} fichiers obfusqués")
        return results
    
    def get_techniques(self) -> Dict[str, str]:
        """Retourne les techniques disponibles"""
        return self.techniques
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        avg_reduction = 0
        if self.stats["successful"] > 0:
            avg_reduction = self.stats["size_reduction"] / self.stats["successful"]
        
        return {
            **self.stats,
            "avg_reduction": f"{avg_reduction:.1f}%"
        }
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║                 PEZOR WRAPPER                 ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Obfusquer un fichier                     ║
║  [2] Obfusquer avec unhook                    ║
║  [3] Obfusquer avec syscalls                  ║
║  [4] Obfuscation maximale                     ║
║  [5] Obfusquer plusieurs fichiers             ║
║  [6] Voir les techniques disponibles          ║
║  [7] Statistiques                             ║
║  [8] Installer PEzor                          ║
║  [9] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            input_file = input("Fichier à obfusquer: ").strip()
            if os.path.exists(input_file):
                self.obfuscate(input_file)
            else:
                print_error("Fichier non trouvé")
        
        elif choice == "2":
            input_file = input("Fichier à obfusquer: ").strip()
            if os.path.exists(input_file):
                self.obfuscate_with_unhook(input_file)
        
        elif choice == "3":
            input_file = input("Fichier à obfusquer: ").strip()
            if os.path.exists(input_file):
                self.obfuscate_with_syscalls(input_file)
        
        elif choice == "4":
            input_file = input("Fichier à obfusquer: ").strip()
            if os.path.exists(input_file):
                self.obfuscate_maximum(input_file)
        
        elif choice == "5":
            files = input("Fichiers (séparés par des virgules): ").strip()
            file_list = [f.strip() for f in files.split(',')]
            existing = [f for f in file_list if os.path.exists(f)]
            
            if existing:
                technique = input("Technique (standard/unhook/syscalls/maximum): ").strip()
                self.batch_obfuscate(existing, technique)
        
        elif choice == "6":
            techniques = self.get_techniques()
            print_info("\nTechniques disponibles:")
            for tech, desc in techniques.items():
                print(f"  -{tech}: {desc}")
        
        elif choice == "7":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        elif choice == "8" and not self.installed:
            self.install()


# Point d'entrée pour test
if __name__ == "__main__":
    pezor = PEzorWrapper()
    pezor.display_menu()