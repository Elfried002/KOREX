#!/usr/bin/env python3
# Korex - Safe Subprocess Wrapper
# Version 2.0 avec import conditionnel de psutil

import subprocess
import shlex
import os
import signal
import time
import threading
from typing import List, Optional, Union, Tuple, Dict, Any, Callable
from utils.logger import get_logger
from utils.ascii_art import print_error, print_warning, print_success

logger = get_logger()

# Import conditionnel de psutil
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    psutil = None
    logger.debug("psutil non installé, fonctionnalités limitées pour kill_process_tree")

class CommandError(Exception):
    """Exception levée quand une commande échoue"""
    pass


class TimeoutError(Exception):
    """Exception levée quand une commande timeout"""
    pass


class CommandResult:
    """Classe pour stocker le résultat d'une commande"""
    
    def __init__(self, returncode: int, stdout: str, stderr: str, command: str, duration: float):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
        self.command = command
        self.duration = duration
        self.success = returncode == 0
    
    def __str__(self) -> str:
        status = "✅" if self.success else "❌"
        return f"{status} [{self.duration:.2f}s] {self.command[:50]}..."
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'returncode': self.returncode,
            'stdout': self.stdout,
            'stderr': self.stderr,
            'command': self.command,
            'duration': self.duration,
            'success': self.success
        }


def safe_subprocess(
    command: Union[str, List[str]],
    timeout: Optional[int] = None,
    shell: bool = False,
    capture_output: bool = True,
    check: bool = False,
    cwd: Optional[str] = None,
    env: Optional[Dict[str, str]] = None,
    input_data: Optional[str] = None,
    suppress_errors: bool = False,
    log_output: bool = True,
    callback: Optional[Callable] = None
) -> CommandResult:
    """
    Exécute une commande système de façon sécurisée
    
    Args:
        command: Commande à exécuter (string ou liste)
        timeout: Timeout en secondes (None = pas de timeout)
        shell: Utiliser le shell (déconseillé sauf si nécessaire)
        capture_output: Capturer stdout/stderr
        check: Lever une exception si le code de retour n'est pas 0
        cwd: Répertoire de travail
        env: Variables d'environnement
        input_data: Données à envoyer sur stdin
        suppress_errors: Supprimer l'affichage des erreurs
        log_output: Logger la sortie de la commande
        callback: Fonction de callback appelée périodiquement
        
    Returns:
        CommandResult: Résultat de la commande
        
    Raises:
        CommandError: Si la commande échoue et check=True
        TimeoutError: Si la commande timeout
    """
    
    # Formater la commande pour le log
    if isinstance(command, list):
        cmd_str = ' '.join(shlex.quote(str(c)) for c in command)
    else:
        cmd_str = command
    
    start_time = time.time()
    
    logger.debug(f"Exécution: {cmd_str}")
    
    # Configuration de l'exécution
    if capture_output:
        stdout = subprocess.PIPE
        stderr = subprocess.PIPE
    else:
        stdout = None
        stderr = None
    
    try:
        # Préparer l'environnement
        if env:
            proc_env = os.environ.copy()
            proc_env.update(env)
        else:
            proc_env = None
        
        # Exécuter la commande
        if shell and isinstance(command, str):
            # Mode shell (dangereux, à éviter)
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=stdout,
                stderr=stderr,
                stdin=subprocess.PIPE if input_data else None,
                cwd=cwd,
                env=proc_env,
                preexec_fn=os.setsid if os.name == 'posix' else None,
                text=True
            )
        else:
            # Mode sécurisé (recommandé)
            if isinstance(command, str):
                cmd_list = shlex.split(command)
            else:
                cmd_list = [str(c) for c in command]
            
            process = subprocess.Popen(
                cmd_list,
                stdout=stdout,
                stderr=stderr,
                stdin=subprocess.PIPE if input_data else None,
                cwd=cwd,
                env=proc_env,
                preexec_fn=os.setsid if os.name == 'posix' else None,
                text=True
            )
        
        # Envoyer les données sur stdin si nécessaire
        if input_data:
            process.stdin.write(input_data)
            process.stdin.close()
        
        # Thread pour les callbacks périodiques
        stop_monitoring = threading.Event()
        
        def monitor_process():
            while not stop_monitoring.is_set() and process.poll() is None:
                if callback:
                    try:
                        callback()
                    except:
                        pass
                time.sleep(0.1)
        
        monitor_thread = None
        if callback:
            monitor_thread = threading.Thread(target=monitor_process)
            monitor_thread.daemon = True
            monitor_thread.start()
        
        # Attendre avec timeout
        try:
            stdout_data, stderr_data = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            # Tuer le processus et ses enfants
            if os.name == 'posix':
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                    time.sleep(1)
                    os.killpg(process.pid, signal.SIGKILL)
                except:
                    pass
            else:
                process.kill()
            
            process.wait()
            
            if monitor_thread:
                stop_monitoring.set()
                monitor_thread.join(timeout=1)
            
            duration = time.time() - start_time
            error_msg = f"Commande timeout après {timeout}s: {cmd_str}"
            logger.error(error_msg)
            
            if not suppress_errors:
                print_error(error_msg)
            
            raise TimeoutError(error_msg)
        
        if monitor_thread:
            stop_monitoring.set()
            monitor_thread.join(timeout=1)
        
        duration = time.time() - start_time
        
        # Créer le résultat
        result = CommandResult(
            returncode=process.returncode,
            stdout=stdout_data if stdout_data else '',
            stderr=stderr_data if stderr_data else '',
            command=cmd_str,
            duration=duration
        )
        
        # Logger la sortie si demandé
        if log_output and result.stdout and not suppress_errors:
            logger.debug(f"stdout: {result.stdout[:200]}")
        if log_output and result.stderr and not suppress_errors:
            logger.debug(f"stderr: {result.stderr[:200]}")
        
        # Vérifier le code de retour si demandé
        if check and result.returncode != 0:
            error_msg = f"Commande échouée avec code {result.returncode}: {cmd_str}"
            logger.error(error_msg)
            if result.stderr and not suppress_errors:
                print_error(f"stderr: {result.stderr[:200]}")
            raise CommandError(error_msg)
        
        # Logger les erreurs même sans check
        if result.returncode != 0 and result.stderr and not suppress_errors:
            logger.warning(f"Commande non-zero exit {result.returncode}: {cmd_str}")
            if not suppress_errors:
                print_warning(f"Warning: {result.stderr[:200]}")
        
        return result
        
    except FileNotFoundError as e:
        error_msg = f"Commande non trouvée: {cmd_str}"
        logger.error(error_msg)
        if not suppress_errors:
            print_error(error_msg)
        raise CommandError(error_msg) from e
    
    except Exception as e:
        error_msg = f"Erreur inattendue lors de l'exécution: {e}"
        logger.error(error_msg)
        if not suppress_errors:
            print_error(error_msg)
        raise CommandError(error_msg) from e


def run_command(
    command: Union[str, List[str]],
    **kwargs
) -> Tuple[int, str, str]:
    """
    Version simplifiée pour exécuter une commande et retourner (code, stdout, stderr)
    
    Args:
        command: Commande à exécuter
        **kwargs: Arguments pour safe_subprocess
        
    Returns:
        Tuple[int, str, str]: (code de retour, stdout, stderr)
    """
    try:
        result = safe_subprocess(command, capture_output=True, **kwargs)
        return result.returncode, result.stdout, result.stderr
    except (CommandError, TimeoutError) as e:
        return -1, "", str(e)


def run_command_simple(
    command: str,
    timeout: Optional[int] = None,
    **kwargs
) -> Optional[str]:
    """
    Version très simplifiée: retourne stdout ou None si erreur
    
    Args:
        command: Commande à exécuter
        timeout: Timeout optionnel
        **kwargs: Arguments supplémentaires
        
    Returns:
        Optional[str]: stdout ou None si erreur
    """
    try:
        result = safe_subprocess(command, timeout=timeout, capture_output=True, **kwargs)
        if result.success:
            return result.stdout
        return None
    except:
        return None


def run_command_with_progress(
    command: Union[str, List[str]],
    description: str = "Exécution",
    **kwargs
) -> CommandResult:
    """
    Exécute une commande avec affichage de progression
    
    Args:
        command: Commande à exécuter
        description: Description pour l'affichage
        **kwargs: Arguments pour safe_subprocess
        
    Returns:
        CommandResult: Résultat
    """
    import itertools
    import threading
    import time
    
    spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
    stop_spinner = threading.Event()
    
    def spin():
        while not stop_spinner.is_set():
            print(f"\r{next(spinner)} {description}...", end='', flush=True)
            time.sleep(0.1)
    
    def callback():
        # Callback appelé périodiquement
        pass
    
    spinner_thread = threading.Thread(target=spin)
    spinner_thread.daemon = True
    spinner_thread.start()
    
    try:
        result = safe_subprocess(command, callback=callback, **kwargs)
        stop_spinner.set()
        spinner_thread.join(timeout=1)
        
        if result.success:
            print(f"\r✅ {description} terminé ({result.duration:.2f}s)")
        else:
            print(f"\r❌ {description} échoué ({result.duration:.2f}s)")
        
        return result
    except Exception as e:
        stop_spinner.set()
        spinner_thread.join(timeout=1)
        print(f"\r❌ {description} - {e}")
        raise


def check_tool_available(tool_name: str) -> bool:
    """
    Vérifie si un outil est disponible dans le PATH
    
    Args:
        tool_name (str): Nom de l'outil
        
    Returns:
        bool: True si disponible
    """
    try:
        result = safe_subprocess(['which', tool_name], capture_output=True, suppress_errors=True)
        return result.success and result.stdout.strip() != ''
    except:
        return False


def get_command_output(command: Union[str, List[str]], **kwargs) -> str:
    """
    Exécute une commande et retourne stdout (lève une exception si erreur)
    
    Args:
        command: Commande à exécuter
        **kwargs: Arguments pour safe_subprocess
        
    Returns:
        str: stdout de la commande
        
    Raises:
        CommandError: Si la commande échoue
    """
    result = safe_subprocess(command, capture_output=True, check=True, **kwargs)
    return result.stdout


def run_in_background(command: Union[str, List[str]], **kwargs) -> subprocess.Popen:
    """
    Lance une commande en arrière-plan
    
    Args:
        command: Commande à exécuter
        **kwargs: Arguments pour subprocess.Popen
        
    Returns:
        subprocess.Popen: Processus lancé
    """
    if isinstance(command, list):
        cmd_list = [str(c) for c in command]
    else:
        cmd_list = shlex.split(command)
    
    # Configuration par défaut
    default_kwargs = {
        'stdout': subprocess.DEVNULL,
        'stderr': subprocess.DEVNULL,
        'stdin': subprocess.DEVNULL,
        'start_new_session': True
    }
    default_kwargs.update(kwargs)
    
    logger.debug(f"Lancement en arrière-plan: {' '.join(cmd_list)}")
    
    return subprocess.Popen(cmd_list, **default_kwargs)


def kill_process_tree(pid: int, timeout: int = 5) -> bool:
    """
    Tue un processus et tous ses enfants
    
    Args:
        pid: PID du processus
        timeout: Timeout d'attente
        
    Returns:
        bool: True si tué avec succès
    """
    try:
        if os.name == 'posix':
            # Envoyer SIGTERM
            os.killpg(pid, signal.SIGTERM)
            
            # Attendre
            for _ in range(timeout):
                try:
                    os.kill(pid, 0)
                    time.sleep(1)
                except OSError:
                    return True
            
            # Forcer SIGKILL
            os.killpg(pid, signal.SIGKILL)
            return True
        else:
            # Version Windows
            if PSUTIL_AVAILABLE:
                parent = psutil.Process(pid)
                for child in parent.children(recursive=True):
                    child.kill()
                parent.kill()
                return True
            else:
                # Fallback simple
                logger.warning("psutil non installé, kill_process_tree limité")
                try:
                    import ctypes
                    kernel32 = ctypes.windll.kernel32
                    handle = kernel32.OpenProcess(1, False, pid)
                    kernel32.TerminateProcess(handle, 0)
                    kernel32.CloseHandle(handle)
                    return True
                except:
                    return False
    except:
        return False


# Tests
if __name__ == "__main__":
    print("=== Tests Subprocess Wrapper v2.0 ===\n")
    
    # Test commande simple
    code, out, err = run_command(['echo', 'Hello Korex'])
    print(f"Commande simple: code={code}, out='{out.strip()}'")
    
    # Test avec progression
    result = run_command_with_progress(['sleep', '2'], description="Test de progression")
    print(f"Résultat: {result}")
    
    # Test commande inexistante
    code, out, err = run_command(['command_inexistante'])
    print(f"Commande inexistante: code={code}, err='{err}'")
    
    # Test disponibilité outil
    print(f"nmap disponible: {check_tool_available('nmap')}")
    print(f"outil_fake disponible: {check_tool_available('outil_fake')}")