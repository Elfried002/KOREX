#!/usr/bin/env python3
# Korex - Logging System
# Version 2.0 avec support des logs structurés

import os
import sys
import json
import logging
import logging.handlers
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from enum import Enum

class LogLevel(Enum):
    """Niveaux de log"""
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL
    SUCCESS = 25  # Niveau personnalisé entre INFO et WARNING


# Ajouter le niveau SUCCESS
logging.addLevelName(LogLevel.SUCCESS.value, 'SUCCESS')


class Logger:
    """
    Système de logging centralisé pour Korex
    Supporte les logs console et fichier avec rotation
    Format JSON structuré pour l'analyse
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """Singleton pattern pour avoir un seul logger"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialisation du logger (une seule fois)"""
        if Logger._initialized:
            return
        
        # Créer le répertoire de logs
        self.log_dir = os.path.expanduser("~/.korex/logs")
        os.makedirs(self.log_dir, exist_ok=True)
        
        # Fichiers de log
        self.log_file = os.path.join(
            self.log_dir, 
            f"korex_{datetime.now().strftime('%Y%m%d')}.log"
        )
        self.json_log_file = os.path.join(
            self.log_dir,
            f"korex_{datetime.now().strftime('%Y%m%d')}.json"
        )
        self.error_log_file = os.path.join(
            self.log_dir,
            f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        )
        
        # Configuration du logger
        self.logger = logging.getLogger('Korex')
        self.logger.setLevel(logging.DEBUG)
        
        # Éviter les doublons de handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Format des logs texte
        self.text_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler pour fichier texte avec rotation (10 Mo max, 5 fichiers)
        file_handler = logging.handlers.RotatingFileHandler(
            self.log_file, maxBytes=10*1024*1024, backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(self.text_formatter)
        self.logger.addHandler(file_handler)
        
        # Handler pour fichier d'erreurs
        error_handler = logging.handlers.RotatingFileHandler(
            self.error_log_file, maxBytes=5*1024*1024, backupCount=3
        )
        error_handler.setLevel(logging.WARNING)
        error_handler.setFormatter(self.text_formatter)
        self.logger.addHandler(error_handler)
        
        # Handler pour console (uniquement INFO et plus)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(self.text_formatter)
        self.logger.addHandler(console_handler)
        
        # Handler pour logs JSON
        self.json_handler = None
        self._setup_json_handler()
        
        Logger._initialized = True
        
        # Log de démarrage
        self.info("=" * 60)
        self.info(f"Korex v2.0 démarré")
        self.info(f"Log file: {self.log_file}")
        self.info(f"JSON log: {self.json_log_file}")
        self.info("=" * 60)
    
    def _setup_json_handler(self):
        """Configure le handler JSON"""
        try:
            class JSONFormatter(logging.Formatter):
                def format(self, record):
                    log_entry = {
                        'timestamp': datetime.now().isoformat(),
                        'level': record.levelname,
                        'module': record.module,
                        'line': record.lineno,
                        'message': record.getMessage()
                    }
                    
                    # Ajouter les attributs personnalisés
                    if hasattr(record, 'session_id'):
                        log_entry['session_id'] = record.session_id
                    if hasattr(record, 'user'):
                        log_entry['user'] = record.user
                    if hasattr(record, 'data'):
                        log_entry['data'] = record.data
                    
                    return json.dumps(log_entry)
            
            json_handler = logging.handlers.RotatingFileHandler(
                self.json_log_file, maxBytes=10*1024*1024, backupCount=5
            )
            json_handler.setLevel(logging.DEBUG)
            json_handler.setFormatter(JSONFormatter())
            self.logger.addHandler(json_handler)
            
        except Exception as e:
            self.logger.warning(f"Impossible de configurer les logs JSON: {e}")
    
    def _log(self, level: int, message: str, **kwargs):
        """
        Méthode interne pour logger avec attributs supplémentaires
        
        Args:
            level: Niveau de log
            message: Message à logger
            **kwargs: Attributs supplémentaires
        """
        extra = {}
        if kwargs:
            # Créer un record avec des attributs personnalisés
            record = logging.LogRecord(
                name=self.logger.name,
                level=level,
                pathname='',
                lineno=0,
                msg=message,
                args=(),
                exc_info=None
            )
            for key, value in kwargs.items():
                setattr(record, key, value)
            extra = kwargs
        
        self.logger.log(level, message, extra=extra)
    
    def debug(self, message: str, **kwargs):
        """Log niveau DEBUG"""
        self._log(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log niveau INFO"""
        self._log(logging.INFO, message, **kwargs)
    
    def success(self, message: str, **kwargs):
        """Log niveau SUCCESS"""
        self._log(LogLevel.SUCCESS.value, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log niveau WARNING"""
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log niveau ERROR"""
        self._log(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log niveau CRITICAL"""
        self._log(logging.CRITICAL, message, **kwargs)
    
    def exception(self, message: str, **kwargs):
        """Log une exception avec traceback"""
        self.logger.exception(message, extra=kwargs)
    
    def session_log(self, session_id: str, message: str, level: str = "info"):
        """
        Log spécifique à une session
        
        Args:
            session_id: ID de la session
            message: Message à logger
            level: Niveau de log
        """
        log_method = getattr(self, level.lower(), self.info)
        log_method(f"[Session {session_id}] {message}", session_id=session_id)
    
    def get_log_file(self) -> str:
        """Retourne le chemin du fichier de log actuel"""
        return self.log_file
    
    def get_recent_logs(self, lines: int = 50, level: Optional[str] = None) -> list:
        """
        Récupère les dernières lignes du log
        
        Args:
            lines (int): Nombre de lignes à récupérer
            level (str): Filtrer par niveau
            
        Returns:
            list: Dernières lignes du log
        """
        try:
            with open(self.log_file, 'r') as f:
                all_lines = f.readlines()
                
                if level:
                    filtered = [l for l in all_lines if f"| {level.upper():8} |" in l]
                    return filtered[-lines:]
                else:
                    return all_lines[-lines:]
        except Exception:
            return []
    
    def get_logs_by_session(self, session_id: str, max_lines: int = 100) -> list:
        """
        Récupère les logs d'une session spécifique
        
        Args:
            session_id: ID de la session
            max_lines: Nombre maximum de lignes
            
        Returns:
            list: Logs de la session
        """
        try:
            with open(self.log_file, 'r') as f:
                all_lines = f.readlines()
                session_logs = [l for l in all_lines if f"[Session {session_id}]" in l]
                return session_logs[-max_lines:]
        except Exception:
            return []
    
    def export_for_report(self, max_lines: int = 200) -> str:
        """
        Exporte les logs pour inclusion dans un rapport
        
        Args:
            max_lines: Nombre maximum de lignes
            
        Returns:
            str: Logs formatés pour rapport
        """
        recent = self.get_recent_logs(max_lines)
        return "".join(recent)
    
    def clear_logs(self, older_than_days: int = 30):
        """
        Supprime les logs plus vieux que X jours
        
        Args:
            older_than_days: Nombre de jours
        """
        import time
        now = time.time()
        cutoff = now - (older_than_days * 86400)
        
        for log_file in [self.log_file, self.json_log_file, self.error_log_file]:
            if os.path.exists(log_file):
                if os.path.getmtime(log_file) < cutoff:
                    os.remove(log_file)
                    self.info(f"Ancien log supprimé: {log_file}")


# Instance globale pour utilisation facile
_logger = None

def get_logger() -> Logger:
    """Retourne l'instance unique du logger"""
    global _logger
    if _logger is None:
        _logger = Logger()
    return _logger


# Fonctions de convenance
def log_debug(msg: str, **kwargs):
    get_logger().debug(msg, **kwargs)

def log_info(msg: str, **kwargs):
    get_logger().info(msg, **kwargs)

def log_success(msg: str, **kwargs):
    get_logger().success(msg, **kwargs)

def log_warning(msg: str, **kwargs):
    get_logger().warning(msg, **kwargs)

def log_error(msg: str, **kwargs):
    get_logger().error(msg, **kwargs)

def log_critical(msg: str, **kwargs):
    get_logger().critical(msg, **kwargs)

def log_exception(msg: str, **kwargs):
    get_logger().exception(msg, **kwargs)


# Alias pour rétrocompatibilité
log = get_logger


# Test
if __name__ == "__main__":
    logger = get_logger()
    logger.debug("Message de debug")
    logger.info("Message d'information")
    logger.success("Opération réussie!")
    logger.warning("Message d'avertissement")
    logger.error("Message d'erreur")
    
    # Log avec session
    logger.session_log("MSF-01", "Connexion établie")
    logger.session_log("MSF-01", "Commande exécutée: whoami")
    
    print(f"\nLogs sauvegardés dans: {logger.get_log_file()}")
    print("\nDerniers logs:")
    for line in logger.get_recent_logs(5):
        print(line.strip())