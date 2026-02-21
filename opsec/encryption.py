#!/usr/bin/env python3
# Korex - Encryption Manager
# Gestion du chiffrement des communications C2

import os
import sys
import json
import base64
import hashlib
import secrets
from typing import Dict, List, Optional, Tuple, Any, Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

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

class EncryptionManager:
    """
    Gestionnaire de chiffrement pour Korex
    - Chiffrement symétrique (AES, Fernet)
    - Chiffrement asymétrique (RSA)
    - Dérivation de clés (PBKDF2)
    - Signatures et MAC
    """
    
    def __init__(self):
        """Initialise le gestionnaire de chiffrement"""
        self.name = "Encryption Manager"
        self.description = "Gestion du chiffrement des communications"
        
        # Configuration
        self.config_dir = "/etc/korex/encryption"
        self.data_dir = "/usr/share/korex/data/encryption"
        self.keys_dir = f"{self.data_dir}/keys"
        self.config_file = f"{self.config_dir}/encryption_config.json"
        
        # Algorithmes supportés
        self.symmetric_algorithms = {
            "fernet": self._encrypt_fernet,
            "aes_gcm": self._encrypt_aes_gcm,
            "aes_cbc": self._encrypt_aes_cbc,
            "chacha20": self._encrypt_chacha20
        }
        
        self.asymmetric_algorithms = {
            "rsa_oaep": self._encrypt_rsa_oaep,
            "rsa_pkcs1": self._encrypt_rsa_pkcs1
        }
        
        self.hash_algorithms = {
            "sha256": hashlib.sha256,
            "sha512": hashlib.sha512,
            "blake2b": hashlib.blake2b,
            "sha3_256": hashlib.sha3_256
        }
        
        # Configuration par défaut
        self.default_config = {
            "symmetric_algorithm": "fernet",
            "asymmetric_algorithm": "rsa_oaep",
            "hash_algorithm": "sha256",
            "key_size": 2048,
            "iterations": 100000,
            "salt_size": 16,
            "iv_size": 12,
            "tag_size": 16,
            "encoding": "base64"
        }
        
        self.config = self.default_config.copy()
        
        # Clés
        self.keys = {
            "symmetric": {},
            "asymmetric": {
                "private": {},
                "public": {}
            },
            "session": {}
        }
        
        # Statistiques
        self.stats = {
            "encryptions": 0,
            "decryptions": 0,
            "keys_generated": 0,
            "keys_rotated": 0
        }
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        ensure_dir(self.keys_dir)
        
        # Charger la configuration
        self._load_config()
        self._load_keys()
    
    def _load_config(self):
        """Charge la configuration"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    self.config.update(loaded)
                print_success("Configuration chiffrement chargée")
            except Exception as e:
                print_warning(f"Erreur chargement config: {e}")
    
    def _save_config(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print_error(f"Erreur sauvegarde config: {e}")
    
    def _load_keys(self):
        """Charge les clés existantes"""
        key_files = os.listdir(self.keys_dir)
        for key_file in key_files:
            if key_file.endswith('.key'):
                key_id = key_file[:-4]
                try:
                    with open(os.path.join(self.keys_dir, key_file), 'rb') as f:
                        key_data = f.read()
                    
                    if key_file.startswith('sym_'):
                        self.keys["symmetric"][key_id] = key_data
                    elif key_file.startswith('priv_'):
                        self.keys["asymmetric"]["private"][key_id] = key_data
                    elif key_file.startswith('pub_'):
                        self.keys["asymmetric"]["public"][key_id] = key_data
                except:
                    pass
    
    def _save_key(self, key_type: str, key_id: str, key_data: bytes):
        """
        Sauvegarde une clé
        
        Args:
            key_type: Type de clé (sym, priv, pub)
            key_id: Identifiant de la clé
            key_data: Données de la clé
        """
        key_file = os.path.join(self.keys_dir, f"{key_type}_{key_id}.key")
        with open(key_file, 'wb') as f:
            f.write(key_data)
    
    def generate_symmetric_key(self, key_id: Optional[str] = None) -> str:
        """
        Génère une clé symétrique
        
        Args:
            key_id: Identifiant de la clé (optionnel)
            
        Returns:
            str: Identifiant de la clé
        """
        if key_id is None:
            key_id = f"sym_{random_string(12)}"
        
        # Générer la clé selon l'algorithme
        if self.config["symmetric_algorithm"] == "fernet":
            key = Fernet.generate_key()
        else:
            # Clé AES 256 bits
            key = secrets.token_bytes(32)
        
        self.keys["symmetric"][key_id] = key
        self._save_key("sym", key_id, key)
        self.stats["keys_generated"] += 1
        
        print_success(f"Clé symétrique générée: {key_id}")
        return key_id
    
    def generate_asymmetric_keypair(self, key_id: Optional[str] = None) -> Tuple[str, str]:
        """
        Génère une paire de clés asymétriques (RSA)
        
        Args:
            key_id: Identifiant de base pour les clés
            
        Returns:
            Tuple[str, str]: (id_clé_privée, id_clé_publique)
        """
        if key_id is None:
            key_id = f"rsa_{random_string(8)}"
        
        priv_id = f"priv_{key_id}"
        pub_id = f"pub_{key_id}"
        
        # Générer la paire RSA
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=self.config["key_size"],
            backend=default_backend()
        )
        
        # Sauvegarder la clé privée
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        self.keys["asymmetric"]["private"][priv_id] = private_pem
        self._save_key("priv", key_id, private_pem)
        
        # Sauvegarder la clé publique
        public_key = private_key.public_key()
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        self.keys["asymmetric"]["public"][pub_id] = public_pem
        self._save_key("pub", key_id, public_pem)
        
        self.stats["keys_generated"] += 2
        
        print_success(f"Paire de clés RSA générée: {key_id}")
        return priv_id, pub_id
    
    def derive_key_from_password(self,
                                password: str,
                                salt: Optional[bytes] = None,
                                key_length: int = 32) -> Tuple[bytes, bytes]:
        """
        Dérive une clé à partir d'un mot de passe (PBKDF2)
        
        Args:
            password: Mot de passe
            salt: Sel (généré si None)
            key_length: Longueur de la clé désirée
            
        Returns:
            Tuple[bytes, bytes]: (clé, sel)
        """
        if salt is None:
            salt = secrets.token_bytes(self.config["salt_size"])
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=key_length,
            salt=salt,
            iterations=self.config["iterations"],
            backend=default_backend()
        )
        
        key = kdf.derive(password.encode())
        return key, salt
    
    def _encrypt_fernet(self, data: bytes, key: bytes) -> bytes:
        """Chiffrement avec Fernet"""
        f = Fernet(key)
        return f.encrypt(data)
    
    def _decrypt_fernet(self, data: bytes, key: bytes) -> bytes:
        """Déchiffrement avec Fernet"""
        f = Fernet(key)
        return f.decrypt(data)
    
    def _encrypt_aes_gcm(self, data: bytes, key: bytes) -> bytes:
        """Chiffrement AES-GCM"""
        iv = secrets.token_bytes(self.config["iv_size"])
        cipher = Cipher(algorithms.AES(key), modes.GCM(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data) + encryptor.finalize()
        return iv + encryptor.tag + ciphertext
    
    def _decrypt_aes_gcm(self, data: bytes, key: bytes) -> bytes:
        """Déchiffrement AES-GCM"""
        iv = data[:self.config["iv_size"]]
        tag = data[self.config["iv_size"]:self.config["iv_size"] + self.config["tag_size"]]
        ciphertext = data[self.config["iv_size"] + self.config["tag_size"]:]
        
        cipher = Cipher(algorithms.AES(key), modes.GCM(iv, tag), backend=default_backend())
        decryptor = cipher.decryptor()
        return decryptor.update(ciphertext) + decryptor.finalize()
    
    def _encrypt_aes_cbc(self, data: bytes, key: bytes) -> bytes:
        """Chiffrement AES-CBC"""
        iv = secrets.token_bytes(16)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        
        # Padding PKCS7
        pad_length = 16 - (len(data) % 16)
        padded_data = data + bytes([pad_length] * pad_length)
        
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        return iv + ciphertext
    
    def _decrypt_aes_cbc(self, data: bytes, key: bytes) -> bytes:
        """Déchiffrement AES-CBC"""
        iv = data[:16]
        ciphertext = data[16:]
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Enlever le padding PKCS7
        pad_length = padded_data[-1]
        return padded_data[:-pad_length]
    
    def _encrypt_chacha20(self, data: bytes, key: bytes) -> bytes:
        """Chiffrement ChaCha20"""
        nonce = secrets.token_bytes(16)
        algorithm = algorithms.ChaCha20(key, nonce)
        cipher = Cipher(algorithm, mode=None, backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data)
        return nonce + ciphertext
    
    def _decrypt_chacha20(self, data: bytes, key: bytes) -> bytes:
        """Déchiffrement ChaCha20"""
        nonce = data[:16]
        ciphertext = data[16:]
        algorithm = algorithms.ChaCha20(key, nonce)
        cipher = Cipher(algorithm, mode=None, backend=default_backend())
        decryptor = cipher.decryptor()
        return decryptor.update(ciphertext)
    
    def _encrypt_rsa_oaep(self, data: bytes, public_key_pem: bytes) -> bytes:
        """Chiffrement RSA-OAEP"""
        public_key = serialization.load_pem_public_key(public_key_pem, backend=default_backend())
        ciphertext = public_key.encrypt(
            data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return ciphertext
    
    def _decrypt_rsa_oaep(self, data: bytes, private_key_pem: bytes) -> bytes:
        """Déchiffrement RSA-OAEP"""
        private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        plaintext = private_key.decrypt(
            data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return plaintext
    
    def _encrypt_rsa_pkcs1(self, data: bytes, public_key_pem: bytes) -> bytes:
        """Chiffrement RSA-PKCS1"""
        public_key = serialization.load_pem_public_key(public_key_pem, backend=default_backend())
        ciphertext = public_key.encrypt(
            data,
            padding.PKCS1v15()
        )
        return ciphertext
    
    def _decrypt_rsa_pkcs1(self, data: bytes, private_key_pem: bytes) -> bytes:
        """Déchiffrement RSA-PKCS1"""
        private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        plaintext = private_key.decrypt(
            data,
            padding.PKCS1v15()
        )
        return plaintext
    
    def encrypt(self,
               data: Union[str, bytes],
               key_id: Optional[str] = None,
               algorithm: Optional[str] = None) -> Dict[str, Any]:
        """
        Chiffre des données
        
        Args:
            data: Données à chiffrer
            key_id: Identifiant de la clé
            algorithm: Algorithme à utiliser
            
        Returns:
            Dict[str, Any]: Résultat du chiffrement
        """
        if isinstance(data, str):
            data = data.encode()
        
        if algorithm is None:
            algorithm = self.config["symmetric_algorithm"]
        
        # Obtenir la clé
        if key_id is None:
            # Générer une nouvelle clé
            key_id = self.generate_symmetric_key()
        
        key = self.keys["symmetric"].get(key_id)
        if key is None:
            raise ValueError(f"Clé {key_id} non trouvée")
        
        # Chiffrer
        encrypt_func = self.symmetric_algorithms.get(algorithm)
        if encrypt_func is None:
            raise ValueError(f"Algorithme {algorithm} non supporté")
        
        ciphertext = encrypt_func(data, key)
        
        # Encoder si nécessaire
        if self.config["encoding"] == "base64":
            encoded = base64.b64encode(ciphertext).decode()
        else:
            encoded = ciphertext.hex()
        
        self.stats["encryptions"] += 1
        
        return {
            "key_id": key_id,
            "algorithm": algorithm,
            "data": encoded,
            "encoding": self.config["encoding"]
        }
    
    def decrypt(self,
               encrypted_data: Dict[str, Any],
               key_id: Optional[str] = None) -> str:
        """
        Déchiffre des données
        
        Args:
            encrypted_data: Données chiffrées
            key_id: Identifiant de la clé (optionnel)
            
        Returns:
            str: Données déchiffrées
        """
        if key_id is None:
            key_id = encrypted_data.get("key_id")
        
        algorithm = encrypted_data.get("algorithm", self.config["symmetric_algorithm"])
        encoded_data = encrypted_data["data"]
        encoding = encrypted_data.get("encoding", "base64")
        
        # Décoder
        if encoding == "base64":
            ciphertext = base64.b64decode(encoded_data)
        else:
            ciphertext = bytes.fromhex(encoded_data)
        
        # Obtenir la clé
        key = self.keys["symmetric"].get(key_id)
        if key is None:
            raise ValueError(f"Clé {key_id} non trouvée")
        
        # Déchiffrer
        decrypt_func = self._get_decrypt_function(algorithm)
        if decrypt_func is None:
            raise ValueError(f"Algorithme {algorithm} non supporté")
        
        plaintext = decrypt_func(ciphertext, key)
        
        self.stats["decryptions"] += 1
        
        return plaintext.decode()
    
    def _get_decrypt_function(self, algorithm: str):
        """Retourne la fonction de déchiffrement appropriée"""
        decrypt_map = {
            "fernet": self._decrypt_fernet,
            "aes_gcm": self._decrypt_aes_gcm,
            "aes_cbc": self._decrypt_aes_cbc,
            "chacha20": self._decrypt_chacha20
        }
        return decrypt_map.get(algorithm)
    
    def encrypt_asymmetric(self,
                          data: Union[str, bytes],
                          public_key_id: str) -> Dict[str, Any]:
        """
        Chiffre avec une clé publique RSA
        
        Args:
            data: Données à chiffrer
            public_key_id: Identifiant de la clé publique
            
        Returns:
            Dict[str, Any]: Résultat du chiffrement
        """
        if isinstance(data, str):
            data = data.encode()
        
        public_key = self.keys["asymmetric"]["public"].get(public_key_id)
        if public_key is None:
            raise ValueError(f"Clé publique {public_key_id} non trouvée")
        
        algorithm = self.config["asymmetric_algorithm"]
        if algorithm == "rsa_oaep":
            ciphertext = self._encrypt_rsa_oaep(data, public_key)
        else:
            ciphertext = self._encrypt_rsa_pkcs1(data, public_key)
        
        encoded = base64.b64encode(ciphertext).decode()
        
        return {
            "key_id": public_key_id,
            "algorithm": algorithm,
            "data": encoded,
            "encoding": "base64"
        }
    
    def decrypt_asymmetric(self,
                          encrypted_data: Dict[str, Any],
                          private_key_id: str) -> str:
        """
        Déchiffre avec une clé privée RSA
        
        Args:
            encrypted_data: Données chiffrées
            private_key_id: Identifiant de la clé privée
            
        Returns:
            str: Données déchiffrées
        """
        private_key = self.keys["asymmetric"]["private"].get(private_key_id)
        if private_key is None:
            raise ValueError(f"Clé privée {private_key_id} non trouvée")
        
        algorithm = encrypted_data.get("algorithm", self.config["asymmetric_algorithm"])
        encoded_data = encrypted_data["data"]
        ciphertext = base64.b64decode(encoded_data)
        
        if algorithm == "rsa_oaep":
            plaintext = self._decrypt_rsa_oaep(ciphertext, private_key)
        else:
            plaintext = self._decrypt_rsa_pkcs1(ciphertext, private_key)
        
        return plaintext.decode()
    
    def hash_data(self, data: Union[str, bytes], algorithm: Optional[str] = None) -> str:
        """
        Calcule le hash de données
        
        Args:
            data: Données à hasher
            algorithm: Algorithme de hash
            
        Returns:
            str: Hash en hexadécimal
        """
        if isinstance(data, str):
            data = data.encode()
        
        if algorithm is None:
            algorithm = self.config["hash_algorithm"]
        
        hash_func = self.hash_algorithms.get(algorithm)
        if hash_func is None:
            raise ValueError(f"Algorithme {algorithm} non supporté")
        
        h = hash_func()
        h.update(data)
        return h.hexdigest()
    
    def get_key_info(self, key_id: str) -> Dict:
        """
        Retourne les informations sur une clé
        
        Args:
            key_id: Identifiant de la clé
            
        Returns:
            Dict: Informations sur la clé
        """
        if key_id in self.keys["symmetric"]:
            return {
                "type": "symmetric",
                "algorithm": self.config["symmetric_algorithm"],
                "length": len(self.keys["symmetric"][key_id]) * 8
            }
        elif key_id in self.keys["asymmetric"]["private"]:
            return {
                "type": "private",
                "algorithm": "RSA",
                "length": self.config["key_size"]
            }
        elif key_id in self.keys["asymmetric"]["public"]:
            return {
                "type": "public",
                "algorithm": "RSA",
                "length": self.config["key_size"]
            }
        else:
            return {"error": "Clé non trouvée"}
    
    def list_keys(self) -> Dict:
        """Liste toutes les clés disponibles"""
        return {
            "symmetric": list(self.keys["symmetric"].keys()),
            "private": list(self.keys["asymmetric"]["private"].keys()),
            "public": list(self.keys["asymmetric"]["public"].keys())
        }
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        return self.stats.copy()
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║           ENCRYPTION MANAGER                  ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Générer clé symétrique                   ║
║  [2] Générer paire de clés RSA                ║
║  [3] Chiffrer des données                     ║
║  [4] Déchiffrer des données                   ║
║  [5] Chiffrer avec clé publique               ║
║  [6] Déchiffrer avec clé privée               ║
║  [7] Calculer hash                            ║
║  [8] Dériver clé depuis mot de passe          ║
║  [9] Voir les clés disponibles                ║
║  [10] Statistiques                            ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            key_id = self.generate_symmetric_key()
            print_info(f"Clé générée: {key_id}")
        
        elif choice == "2":
            key_id = input("Identifiant (optionnel): ").strip() or None
            priv, pub = self.generate_asymmetric_keypair(key_id)
            print_info(f"Clé privée: {priv}")
            print_info(f"Clé publique: {pub}")
        
        elif choice == "3":
            data = input("Données à chiffrer: ").strip()
            result = self.encrypt(data)
            print_info(f"Résultat: {result['data']}")
        
        elif choice == "4":
            encrypted = input("Données chiffrées: ").strip()
            key_id = input("ID de la clé: ").strip()
            result = self.decrypt({
                "data": encrypted,
                "key_id": key_id,
                "encoding": "base64"
            }, key_id)
            print_info(f"Résultat: {result}")
        
        elif choice == "5":
            data = input("Données à chiffrer: ").strip()
            pub_key = input("ID clé publique: ").strip()
            result = self.encrypt_asymmetric(data, pub_key)
            print_info(f"Résultat: {result['data']}")
        
        elif choice == "6":
            encrypted = input("Données chiffrées: ").strip()
            priv_key = input("ID clé privée: ").strip()
            result = self.decrypt_asymmetric({
                "data": encrypted,
                "encoding": "base64"
            }, priv_key)
            print_info(f"Résultat: {result}")
        
        elif choice == "7":
            data = input("Données à hasher: ").strip()
            hash_value = self.hash_data(data)
            print_info(f"Hash: {hash_value}")
        
        elif choice == "8":
            password = input("Mot de passe: ").strip()
            key, salt = self.derive_key_from_password(password)
            print_info(f"Clé: {base64.b64encode(key).decode()}")
            print_info(f"Sel: {base64.b64encode(salt).decode()}")
        
        elif choice == "9":
            keys = self.list_keys()
            print_info("\nClés symétriques:")
            for key in keys["symmetric"]:
                print(f"  • {key}")
            print_info("\nClés privées:")
            for key in keys["private"]:
                print(f"  • {key}")
            print_info("\nClés publiques:")
            for key in keys["public"]:
                print(f"  • {key}")
        
        elif choice == "10":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")


# Point d'entrée pour test
if __name__ == "__main__":
    encryption = EncryptionManager()
    encryption.display_menu()