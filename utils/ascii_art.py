#!/usr/bin/env python3
# Korex - ASCII Art et couleurs
# Version 2.0 avec nouvelles bannières

import os
import sys
from colorama import Fore, Back, Style, init

# Initialiser Colorama
init(autoreset=True)

# ============================================================================
# BANNIÈRE PRINCIPALE
# ============================================================================

KOREX_BANNER = f"""
{Fore.RED}
██╗  ██╗ ██████╗ ██████╗ ███████╗██╗  ██╗
██║ ██╔╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝
█████╔╝ ██║   ██║██████╔╝█████╗   ╚███╔╝ 
██╔═██╗ ██║   ██║██╔══██╗██╔══╝   ██╔██╗ 
██║  ██╗╚██████╔╝██║  ██║███████╗██╔╝ ██╗
╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{Fore.YELLOW}
            Advanced Offensive Framework
         "Core of your offensive operations"
{Fore.CYAN}
         ╔═════════════════════════════════╗
         ║ Orchestrate | Exploit | Report  ║
         ║            v2.0 - 2026          ║
         ╚═════════════════════════════════╝ 
{Style.RESET_ALL}
"""

# ============================================================================
# BANNIÈRES DES MODULES PRINCIPAUX
# ============================================================================

MENU_HEADER = f"""
{Fore.CYAN}
╔═══════════════════════════════════════════════════════════╗
║                   K O R E X   v 2 . 0                     ║
║               Core of your offensive operations           ║
╚═══════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

HELP_BANNER = f"""
{Fore.MAGENTA}
╔═══════════════════════════════════════════════════════════╗
║                    KOREX HELP SYSTEM v2.0                 ║
║              Documentation complète & exemples            ║
╚═══════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

RECON_BANNER = f"""
{Fore.GREEN}
    ╔═══════════════════════════════════════════════╗
    ║              RECONNAISSANCE MODULE            ║
    ║            Nmap | Rustscan | Masscan          ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

PAYLOAD_BANNER = f"""
{Fore.BLUE}
    ╔═══════════════════════════════════════════════╗
    ║                  PAYLOAD FACTORY              ║
    ║        Msfvenom | Donut | Veil | Shellter     ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

C2_BANNER = f"""
{Fore.YELLOW}
    ╔═══════════════════════════════════════════════╗
    ║                   C2 CONTROLLER               ║
    ║         Metasploit | Empire | Covenant        ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

SESSIONS_BANNER = f"""
{Fore.CYAN}
    ╔═══════════════════════════════════════════════╗
    ║              SESSION AGGREGATOR               ║
    ║         Unified view of all sessions          ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

EXPLOIT_BANNER = f"""
{Fore.RED}
    ╔═══════════════════════════════════════════════╗
    ║               EXPLOITATION MODULE             ║
    ║       EternalBlue | BlueKeep | Auto-pwn       ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

POSTEX_BANNER = f"""
{Fore.MAGENTA}
    ╔═══════════════════════════════════════════════╗
    ║               POST-EXPLOITATION               ║
    ║        winPEAS | Mimikatz | BloodHound        ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

REPORT_BANNER = f"""
{Fore.WHITE}{Back.BLUE}
    ╔═══════════════════════════════════════════════╗
    ║                REPORT ENGINE                  ║
    ║           HTML | PDF | TXT | JSON             ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

# ============================================================================
# NOUVELLES BANNIÈRES POUR LES INTÉGRATIONS
# ============================================================================

SLIVER_BANNER = f"""
{Fore.YELLOW}
    ╔═══════════════════════════════════════════════╗
    ║                 SLIVER C2                     ║
    ║        Cross-platform adversary emulation     ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

MYTHIC_BANNER = f"""
{Fore.PURPLE}
    ╔═══════════════════════════════════════════════╗
    ║                 MYTHIC C2                     ║
    ║        Cross-platform post-exploit C2         ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

COVENANT_BANNER = f"""
{Fore.GREEN}
    ╔═══════════════════════════════════════════════╗
    ║                COVENANT C2                    ║
    ║           .NET command and control            ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

EVASION_BANNER = f"""
{Fore.CYAN}
    ╔═══════════════════════════════════════════════╗
    ║              EVASION TOOLS                    ║
    ║     PEzor | ScareCrow | AMSI.fail             ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

PIVOTING_BANNER = f"""
{Fore.BLUE}
    ╔═══════════════════════════════════════════════╗
    ║              PIVOTING TOOLS                   ║
    ║        Chisel | Ligolo-ng | SOCKS             ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

BLOODHOUND_BANNER = f"""
{Fore.RED}
    ╔═══════════════════════════════════════════════╗
    ║              BLOODHOUND INGESTOR              ║
    ║        Active Directory enumeration           ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

RUBEUS_BANNER = f"""
{Fore.MAGENTA}
    ╔═══════════════════════════════════════════════╗
    ║                 RUBEUS                        ║
    ║           Kerberos abuse toolkit              ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

SEATBELT_BANNER = f"""
{Fore.YELLOW}
    ╔═══════════════════════════════════════════════╗
    ║                SEATBELT                       ║
    ║        Windows security enumeration           ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

OPSEC_BANNER = f"""
{Fore.WHITE}{Back.BLACK}
    ╔═══════════════════════════════════════════════╗
    ║                 OPSEC MODULES                 ║
    ║    Jitter | Fronting | Encryption | Rotation  ║
    ╚═══════════════════════════════════════════════╝
{Style.RESET_ALL}
"""

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def show_main_banner():
    """Affiche la bannière principale"""
    print(KOREX_BANNER)
    print(f"{Fore.YELLOW}    [!] Usage: sudo korex [command] [options]{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}    [!] Tapez 'help' pour la documentation{Style.RESET_ALL}\n")

def show_menu_header():
    """Affiche l'en-tête du menu"""
    print(MENU_HEADER)

def print_help_banner():
    """Affiche la bannière d'aide"""
    print(HELP_BANNER)

def show_module_banner(module_name):
    """
    Affiche la bannière d'un module spécifique
    
    Args:
        module_name (str): Nom du module
    """
    banners = {
        # Modules existants
        'recon': RECON_BANNER,
        'payload': PAYLOAD_BANNER,
        'c2': C2_BANNER,
        'sessions': SESSIONS_BANNER,
        'exploit': EXPLOIT_BANNER,
        'postex': POSTEX_BANNER,
        'report': REPORT_BANNER,
        
        # Modules RATs
        'traditional': f"{Fore.GREEN}{Back.BLACK}RATS TRADITIONNELS{Style.RESET_ALL}",
        'modern': f"{Fore.RED}{Back.BLACK}RATS C2 MODERNES{Style.RESET_ALL}",
        'fileless': f"{Fore.MAGENTA}{Back.BLACK}RATS FILELESS{Style.RESET_ALL}",
        
        # Nouvelles intégrations
        'sliver': SLIVER_BANNER,
        'mythic': MYTHIC_BANNER,
        'covenant': COVENANT_BANNER,
        'evasion': EVASION_BANNER,
        'pivoting': PIVOTING_BANNER,
        'bloodhound': BLOODHOUND_BANNER,
        'rubeus': RUBEUS_BANNER,
        'seatbelt': SEATBELT_BANNER,
        'opsec': OPSEC_BANNER
    }
    print(banners.get(module_name, ""))

def print_color(text, color='white', bright=False):
    """Affiche du texte en couleur"""
    colors = {
        'red': Fore.RED,
        'green': Fore.GREEN,
        'yellow': Fore.YELLOW,
        'blue': Fore.BLUE,
        'magenta': Fore.MAGENTA,
        'cyan': Fore.CYAN,
        'white': Fore.WHITE,
        'black': Fore.BLACK,
        'purple': Fore.MAGENTA,
        'orange': Fore.YELLOW
    }
    
    color_code = colors.get(color, Fore.WHITE)
    bright_code = Style.BRIGHT if bright else ''
    
    print(f"{bright_code}{color_code}{text}{Style.RESET_ALL}")

def clear_screen():
    """Nettoie l'écran"""
    os.system('clear' if os.name == 'posix' else 'cls')

def print_success(message):
    """Affiche un message de succès"""
    print_color(f"✅ {message}", "green", True)

def print_error(message):
    """Affiche un message d'erreur"""
    print_color(f"❌ {message}", "red", True)

def print_info(message):
    """Affiche un message d'information"""
    print_color(f"ℹ️ {message}", "blue")

def print_warning(message):
    """Affiche un avertissement"""
    print_color(f"⚠️ {message}", "yellow", True)

def print_header(title, char="=", width=60):
    """Affiche un en-tête formaté"""
    print_color("\n" + char * width, "cyan")
    print_color(f"{title:^{width}}", "cyan", True)
    print_color(char * width + "\n", "cyan")

def print_separator(char="-", width=60):
    """Affiche un séparateur"""
    print_color(char * width, "blue")

def print_bullet_point(text, level=0):
    """Affiche un point avec indentation"""
    indent = "  " * level
    print_color(f"{indent}• {text}", "white")

def print_table(headers, rows, colors=None):
    """
    Affiche un tableau formaté
    
    Args:
        headers: Liste des en-têtes
        rows: Liste des lignes
        colors: Couleurs pour chaque colonne (optionnel)
    """
    # Calculer les largeurs
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))
    
    # Afficher l'en-tête
    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    print_color(header_line, "cyan", True)
    print_separator("-", len(header_line))
    
    # Afficher les lignes
    for row in rows:
        line_parts = []
        for i, cell in enumerate(row):
            if colors and i < len(colors):
                line_parts.append(print_color(cell.ljust(col_widths[i]), colors[i], output_only=True))
            else:
                line_parts.append(str(cell).ljust(col_widths[i]))
        
        line = " | ".join(line_parts)
        # Enlever les codes couleur pour le calcul
        clean_line = line.replace(Fore.RED, '').replace(Fore.GREEN, '').replace(Fore.YELLOW, '')
        clean_line = clean_line.replace(Fore.BLUE, '').replace(Fore.MAGENTA, '').replace(Fore.CYAN, '')
        clean_line = clean_line.replace(Style.RESET_ALL, '')
        
        print(line)

# Test si exécuté directement
if __name__ == "__main__":
    show_main_banner()
    print_color("Test de toutes les couleurs:", "white", True)
    print_color("Rouge", "red")
    print_color("Vert", "green")
    print_color("Jaune", "yellow")
    print_color("Bleu", "blue")
    print_color("Magenta", "magenta")
    print_color("Cyan", "cyan")
    
    print_header("TEST DES NOUVELLES BANNIÈRES")
    show_module_banner('sliver')
    show_module_banner('mythic')
    show_module_banner('evasion')