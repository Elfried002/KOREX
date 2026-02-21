#!/usr/bin/env python3
# Korex - Help System
# Version 2.0 avec support des nouvelles commandes

import json
import os
from utils.ascii_art import print_help_banner, print_color, clear_screen

class HelpSystem:
    """
    Système de documentation complet pour Korex
    Gère l'affichage de l'aide en mode interactif et commande
    """
    
    def __init__(self):
        """Initialisation du système d'aide"""
        self.help_db = self.load_help_database()
    
    def load_help_database(self):
        """Charge la base de données d'aide depuis le fichier JSON"""
        try:
            help_file = "/usr/share/korex/config/help_database.json"
            if os.path.exists(help_file):
                with open(help_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print_color(f"[!] Erreur chargement help database: {e}", "red")
        
        # Fallback si le fichier n'existe pas
        return self.get_default_help()
    
    def get_default_help(self):
        """Base de données d'aide par défaut"""
        return {
            "general": {
                "name": "Korex",
                "description": "Advanced Offensive Framework",
                "version": "2.0",
                "usage": "sudo korex [command] [options]"
            },
            "interactive_mode": {
                "title": "Mode Interactif",
                "description": "Menu principal avec navigation par numéros",
                "commands": {
                    "01": "Reconnaissance",
                    "02": "Payload Factory (générique)",
                    "03": "RATs Traditionnels (DarkComet, njRAT)",
                    "04": "RATs C2 Modernes (Cobalt Strike, Sliver)",
                    "05": "RATs Fileless (Memory-resident)",
                    "06": "C2 Controller",
                    "07": "Session Aggregator",
                    "08": "Exploitation",
                    "09": "Post-Exploitation",
                    "10": "Report Engine",
                    "11": "C2 Intégrations (Sliver, Mythic)",
                    "12": "Évasion Tools (PEzor, ScareCrow)",
                    "13": "Pivoting (Chisel, Ligolo)",
                    "14": "Post-Ex Avancé (BloodHound, Rubeus)",
                    "15": "OpSec (Jitter, Fronting, Encryption)",
                    "98": "Help",
                    "99": "Exit"
                }
            },
            "command_mode": {
                "title": "Mode Commande Unique",
                "syntax": "sudo korex <commande> [options]",
                "commands": [
                    "recon", "payload", "traditional", "modern", "fileless",
                    "c2", "sessions", "exploit", "postex", "report",
                    "sliver", "mythic", "covenant",
                    "amsifail", "pezor", "scarecrow",
                    "chisel", "ligolo",
                    "bloodhound", "rubeus", "seatbelt",
                    "jitter", "fronting", "encrypt", "rotate",
                    "help"
                ]
            }
        }
    
    def show_interactive_help(self):
        """Affiche l'aide en mode interactif"""
        clear_screen()
        print_help_banner()
        
        print_color("""
    ═══════════════════════════════════════════════════════════ 
                         KOREX HELP SYSTEM v2.0                 
    ═══════════════════════════════════════════════════════════
                                                               
      [1] 📖 MODE INTERACTIF                                   
      [2] ⌨️  MODE COMMANDE UNIQUE                              
      [3] 🧩 MODULES DISPONIBLES                               
      [4] 🔧 CONFIGURATION                                     
      [5] 📚 EXEMPLES PRATIQUES                                
      [6] ❓ FAQ & DÉPANNAGE                                    
      [7] 🆕 NOUVEAUTÉS VERSION 2.0                            
                                                               
      [0] 🔙 RETOUR                                            
                                                               
    ═══════════════════════════════════════════════════════════
        """, "cyan")
        
        choice = input("\nHelp > ").strip()
        
        if choice == "1":
            self.show_interactive_mode_help()
        elif choice == "2":
            self.show_command_mode_help()
        elif choice == "3":
            self.show_modules_help()
        elif choice == "4":
            self.show_config_help()
        elif choice == "5":
            self.show_examples()
        elif choice == "6":
            self.show_faq()
        elif choice == "7":
            self.show_new_features()
        # 0 = retour, on ne fait rien
    
    def show_interactive_mode_help(self):
        """Aide détaillée pour le mode interactif"""
        clear_screen()
        print_color("""
═══════════════════════════════════════════════════════════
                MODE INTERACTIF - DÉTAILS                  
═══════════════════════════════════════════════════════════
                                                           
   Navigation:                                              
  ─────────────────────────────────────────────────────    
  • Tapez le numéro du module (ex: 01)                     
  • Tapez le nom du module (ex: recon)                     
  • Tapez 'help' ou '98' pour cette aide                   
  • Tapez 'exit' ou '99' pour quitter                      
  • Tapez 'clear' pour nettoyer l'écran                    
                                                           
   Modules disponibles:                                     
  ─────────────────────────────────────────────────────    
                                                           
  01 | recon     → Reconnaissance réseau                   
  02 | payload   → Payload Factory (générique)             
  03 | traditional → RATs Traditionnels (DarkComet)        
  04 | modern    → RATs C2 Modernes (Cobalt Strike)        
  05 | fileless  → RATs Fileless (Memory-resident)         
  06 | c2        → Contrôleur C2                           
  07 | sessions  → Agrégateur de sessions                  
  08 | exploit   → Exploitation automatique                
  09 | postex    → Post-exploitation                       
  10 | report    → Générateur de rapports                  
  11 | c2int     → Intégrations C2 (Sliver, Mythic)        
  12 | evasion   → Outils d'évasion (PEzor, ScareCrow)     
  13 | pivoting  → Pivoting (Chisel, Ligolo)               
  14 | postex-adv → Post-Ex avancé (BloodHound, Rubeus)    
  15 | opsec     → OpSec (Jitter, Fronting, Encryption)    
                                                           
═══════════════════════════════════════════════════════════
        """, "yellow")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_command_mode_help(self):
        """Aide détaillée pour le mode commande unique"""
        clear_screen()
        print_color("""
═══════════════════════════════════════════════════════════
              MODE COMMANDE UNIQUE - DÉTAILS               
═══════════════════════════════════════════════════════════
                                                           
   SYNTAXE: sudo korex <commande> [options]                
                                                           
   MODULES GÉNÉRAUX:                                        
  ─────────────────────────────────────────────────────   
                                                           
    RECONNAISSANCE                                         
    korex recon --target 192.168.1.0/24                   
                                                           
    PAYLOAD FACTORY                                        
    korex payload --os windows --lhost 10.0.0.1 --lport 4444
                                                           
    C2 CONTROLLER                                          
    korex c2 --list                                        
                                                           
    SESSION AGGREGATOR                                     
    korex sessions --list                                  
                                                           
     EXPLOITATION                                          
    korex exploit --target 192.168.1.105 --vuln eternalblue
                                                           
    POST-EXPLOITATION                                      
    korex postex --session MSF-01 --module winpeas         
                                                           
    REPORT ENGINE                                          
    korex report --format html --output rapport.html       
                                                           
     MODULES RATS SPÉCIALISÉS:                             
  ─────────────────────────────────────────────────────   
                                                           
    RATS TRADITIONNELS (DarkComet, njRAT)                 
    korex traditional --template darkcomet --lhost 10.0.0.1 --lport 5555
                                                           
    RATS C2 MODERNES (Cobalt Strike, Sliver)              
    korex modern --framework sliver --lhost 10.0.0.1 --lport 8443
                                                           
     RATS FILELESS (Memory-resident)                       
    korex fileless --technique powershell --lhost 10.0.0.1 --lport 8080
                                                           
     INTÉGRATIONS C2:                                      
  ─────────────────────────────────────────────────────   
                                                           
    SLIVER                                                 
    korex sliver --generate --os windows --lhost 10.0.0.1 --lport 4444
                                                           
    MYTHIC                                                 
    korex mythic --auth --generate --payload-type poseidon 
                                                           
    COVENANT                                               
    korex covenant --create-listener --port 443            
                                                           
     OUTILS D'ÉVASION:                                     
  ─────────────────────────────────────────────────────   
                                                           
    AMSI.FAIL                                              
    korex amsifail --bypass amsi --technique reflection    
                                                           
    PEZOR                                                  
    korex pezor --input payload.exe --output obfuscated.exe
                                                           
    SCARECROW                                              
    korex scarecrow --type binary --lhost 10.0.0.1 --lport 4444
                                                           
     OUTILS DE PIVOTING:                                   
  ─────────────────────────────────────────────────────   
                                                           
    CHISEL                                                 
    korex chisel --server --port 8080                      
                                                           
    LIGOLO                                                 
    korex ligolo --proxy --port 11601                      
                                                           
     POST-EXPLOITATION AVANCÉE:                            
  ─────────────────────────────────────────────────────   
                                                           
    BLOODHOUND                                             
    korex bloodhound --sharphound --session MSF-01         
                                                           
    RUBEUS                                                 
    korex rubeus --kerberoast --session MSF-01             
                                                           
    SEATBELT                                               
    korex seatbelt --command SystemInfo --session MSF-01   
                                                           
     MODULES OPSEC:                                        
  ─────────────────────────────────────────────────────   
                                                           
    BEACON JITTER                                          
    korex jitter --generate --beacon-id test               
                                                           
    DOMAIN FRONTING                                        
    korex fronting --test --front cloudfront.net           
                                                           
    ENCRYPTION                                             
    korex encrypt --encrypt --data secret                  
                                                           
    KEY ROTATION                                           
    korex rotate --start                                   
                                                           
═══════════════════════════════════════════════════════════
        """, "yellow")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_modules_help(self):
        """Affiche l'aide détaillée pour chaque module"""
        clear_screen()
        
        modules = [
            ("RECON", "Nmap, Rustscan, Masscan", "recon"),
            ("PAYLOAD", "Msfvenom, Donut, Veil, Shellter", "payload"),
            ("TRADITIONAL", "DarkComet, njRAT, NanoCore, Quasar", "traditional"),
            ("MODERN", "Cobalt Strike, Metasploit, Sliver, Mythic", "modern"),
            ("FILELESS", "PowerShell, WMI, Reflective DLL, .NET", "fileless"),
            ("C2", "Metasploit, Empire, Covenant", "c2"),
            ("SESSIONS", "Agrégateur unifié", "sessions"),
            ("EXPLOIT", "EternalBlue, BlueKeep, Brute-force", "exploit"),
            ("POSTEX", "winPEAS, Mimikatz, BloodHound", "postex"),
            ("REPORT", "HTML, PDF, TXT, JSON", "report"),
            ("SLIVER", "Intégration Sliver C2", "sliver"),
            ("MYTHIC", "Intégration Mythic C2", "mythic"),
            ("COVENANT", "Intégration Covenant C2", "covenant"),
            ("AMSIFAIL", "Générateur bypass AMSI", "amsifail"),
            ("PEZOR", "Obfuscation PE", "pezor"),
            ("SCARECROW", "Générateur EDR bypass", "scarecrow"),
            ("CHISEL", "Tunnel SOCKS5", "chisel"),
            ("LIGOLO", "Pivoting avancé", "ligolo"),
            ("BLOODHOUND", "Collecte AD", "bloodhound"),
            ("RUBEUS", "Attaques Kerberos", "rubeus"),
            ("SEATBELT", "Énumération Windows", "seatbelt"),
            ("JITTER", "Beacon jitter", "jitter"),
            ("FRONTING", "Domain fronting", "fronting"),
            ("ENCRYPT", "Chiffrement", "encrypt"),
            ("ROTATE", "Rotation clés", "rotate")
        ]
        
        for i, (name, desc, cmd) in enumerate(modules, 1):
            print_color(f"""
[{i}] {name}
    ├─ Description: {desc}
    ├─ Commande: korex {cmd} --help
    └─ Exemple: korex {cmd} {self.get_example(cmd)}
            """, "green")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def get_example(self, cmd):
        """Retourne un exemple pour une commande donnée"""
        examples = {
            'recon': '--target 192.168.1.0/24 --quick',
            'payload': '--os windows --lhost 10.0.0.1 --lport 4444',
            'traditional': '--template darkcomet --lhost 10.0.0.1 --lport 5555',
            'modern': '--framework sliver --lhost 10.0.0.1 --lport 443',
            'fileless': '--technique powershell --lhost 10.0.0.1 --lport 8080',
            'c2': '--list',
            'sessions': '--list',
            'exploit': '--target 192.168.1.105 --vuln eternalblue',
            'postex': '--session MSF-01 --module winpeas',
            'report': '--format html --output report.html',
            'sliver': '--generate --os windows --lhost 10.0.0.1 --lport 4444',
            'mythic': '--auth --generate --payload-type poseidon',
            'covenant': '--create-listener --port 443',
            'amsifail': '--bypass amsi',
            'pezor': '--input payload.exe',
            'scarecrow': '--type binary --lhost 10.0.0.1 --lport 4444',
            'chisel': '--server --port 8080',
            'ligolo': '--proxy --port 11601',
            'bloodhound': '--sharphound --session MSF-01',
            'rubeus': '--kerberoast --session MSF-01',
            'seatbelt': '--command SystemInfo --session MSF-01',
            'jitter': '--generate --beacon-id test',
            'fronting': '--test --front cloudfront.net',
            'encrypt': '--encrypt --data secret',
            'rotate': '--status'
        }
        return examples.get(cmd, '')
    
    def show_config_help(self):
        """Affiche l'aide sur la configuration"""
        clear_screen()
        print_color("""
═══════════════════════════════════════════════════════════
                    CONFIGURATION v2.0                      
═══════════════════════════════════════════════════════════
                                                           
  Fichiers de configuration:                               
  ─────────────────────────────────────────────────────   
                                                           
  • /etc/korex/korex.conf     (configuration globale)     
  • ~/.korex/config.conf      (configuration utilisateur) 
  • /usr/share/korex/config/  (autres fichiers)           
                                                           
  NOUVELLES SECTIONS:                                      
  ─────────────────────────────────────────────────────   
                                                           
  [SLIVER]       → Configuration Sliver C2                
  [MYTHIC]       → Configuration Mythic C2                
  [COVENANT]     → Configuration Covenant C2              
  [EVASION]      → Outils d'évasion (PEzor, ScareCrow)    
  [PIVOTING]     → Pivoting (Chisel, Ligolo)              
  [BLOODHOUND]   → Collecte AD                            
  [RUBEUS]       → Attaques Kerberos                      
  [SEATBELT]     → Énumération Windows                    
  [OPSEC]        → OpSec global                           
  [BEACON_JITTER]→ Configuration du jitter                
  [DOMAIN_FRONTING]→ Domain fronting                      
  [ENCRYPTION]   → Paramètres de chiffrement              
  [KEY_ROTATION] → Rotation des clés                      
                                                           
  Commandes utiles:                                        
  ─────────────────────────────────────────────────────   
                                                           
  • Voir la config: cat ~/.korex/config.conf              
  • Éditer la config: nano ~/.korex/config.conf           
  • Réinitialiser: rm ~/.korex/config.conf                
                                                           
═══════════════════════════════════════════════════════════
        """, "cyan")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_examples(self):
        """Affiche des exemples pratiques"""
        clear_screen()
        print_color("""
╔═══════════════════════════════════════════════════════════╗
║                  EXEMPLES PRATIQUES v2.0                  ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║   SCÉNARIO 1: Scan + Exploit + Session                    ║
║  ─────────────────────────────────────────────────────    ║
║                                                           ║
║  # 1. Scanner le réseau                                   ║
║  korex recon --target 192.168.1.0/24 --quick              ║
║                                                           ║
║  # 2. Générer un implant Sliver                           ║
║  korex sliver --generate --os windows --lhost 10.0.0.1    ║
║                                                           ║
║  # 3. Démarrer un listener                                ║
║  korex c2 --start sliver --lport 4444                     ║
║                                                           ║
║  # 4. Voir les sessions                                   ║
║  korex sessions --list                                    ║
║                                                           ║
║  # 5. Post-exploitation avec Seatbelt                     ║
║  korex seatbelt --command SystemInfo --session SLV-01     ║
║                                                           ║
║  # 6. Générer un rapport PDF                              ║
║  korex report --format pdf --output pentest.pdf           ║
║                                                           ║
║                                                           ║
║   SCÉNARIO 2: Pivoting avancé                             ║
║  ─────────────────────────────────────────────────────    ║
║                                                           ║
║  # 1. Démarrer le proxy Ligolo                            ║
║  korex ligolo --proxy --port 11601                        ║
║                                                           ║
║  # 2. Ajouter une route                                   ║
║  korex ligolo --route 192.168.10.0/24                     ║
║                                                           ║
║  # 3. Générer et exécuter l'agent sur la cible            ║
║  korex ligolo --agent --os windows                        ║
║                                                           ║
║  # 4. Scanner le réseau interne                           ║
║  nmap -sV 192.168.10.0/24                                 ║
║                                                           ║
║                                                           ║
║   SCÉNARIO 3: OpSec avancée                               ║
║  ─────────────────────────────────────────────────────    ║
║                                                           ║
║  # 1. Configurer le beacon jitter                         ║
║  korex jitter --set base_interval=60 jitter_percent=30    ║
║                                                           ║
║  # 2. Tester le domain fronting                           ║
║  korex fronting --test --front cloudfront.net             ║
║                                                           ║
║  # 3. Générer une clé de chiffrement                      ║
║  korex encrypt --generate-key                             ║
║                                                           ║
║  # 4. Démarrer la rotation automatique                    ║
║  korex rotate --start                                     ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """, "magenta")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_faq(self):
        """Affiche la FAQ et le dépannage"""
        clear_screen()
        print_color("""
╔═══════════════════════════════════════════════════════════╗
║                      FAQ & DÉPANNAGE                      ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  Q: Comment lancer Korex ?                                ║
║  R: sudo korex (mode interactif)                          ║
║     sudo korex <commande> (mode commande)                 ║
║                                                           ║
║  Q: Quelles sont les nouveautés de la v2.0 ?              ║
║  R: • Intégrations C2 (Sliver, Mythic, Covenant)          ║
║     • Outils d'évasion (PEzor, ScareCrow, AMSI.fail)      ║
║     • Pivoting (Chisel, Ligolo-ng)                        ║
║     • Post-exploitation avancée (BloodHound, Rubeus)      ║
║     • Modules OpSec (jitter, fronting, encryption)        ║
║                                                           ║
║  Q: Où sont sauvegardés les payloads ?                    ║
║  R: Dans /usr/share/korex/payloads/                       ║
║     • Traditionnels: /traditional                         ║
║     • C2 Modernes: /modern_c2                             ║
║     • Fileless: /fileless                                 ║
║                                                           ║
║  Q: Comment installer les nouveaux outils ?               ║
║  R: L'installateur automatique les télécharge dans        ║
║     /opt/korex-tools/ lors de l'installation              ║
║                                                           ║
║  Q: Un outil spécifique n'est pas trouvé ?                ║
║  R: korex --check-deps pour voir les outils manquants     ║
║     Utilisez l'installateur manuel:                       ║
║     python3 /usr/share/korex/installers/tool_installer.py ║
║                                                           ║
║  Q: Comment configurer le beacon jitter ?                 ║
║  R: korex jitter --set base_interval=60 jitter_percent=20 ║
║                                                           ║
║  Q: Comment générer un rapport avec graphiques ?          ║
║  R: korex report --format pdf --template professional     ║
║                                                           ║
║  Q: Où est la documentation complète ?                    ║
║  R: korex help ou https://github.com/Elfried002/KOREX.git ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """, "blue")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_new_features(self):
        """Affiche les nouveautés de la version 2.0"""
        clear_screen()
        print_color("""
╔═══════════════════════════════════════════════════════════╗
║                 NOUVEAUTÉS KOREX v2.0                     ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║      INTÉGRATIONS C2                                      ║
║   ─────────────────────────────────────────────────────   ║
║   • Sliver C2    : Génération d'implants, gestion sessions║
║   • Mythic C2    : API REST, payloads personnalisables    ║
║   • Covenant C2  : Grunts, listeners HTTP/HTTPS           ║
║                                                           ║
║      OUTILS D'ÉVASION                                     ║
║   ─────────────────────────────────────────────────────   ║
║   • PEzor        : Obfuscation et packing de PE           ║
║   • ScareCrow    : Générateur de payloads EDR bypass      ║
║   • AMSI.fail    : Bypass AMSI/WLDP/ETW                   ║
║                                                           ║
║      OUTILS DE PIVOTING                                   ║
║   ─────────────────────────────────────────────────────   ║
║   • Chisel       : Tunnel TCP sur HTTP avec SOCKS5        ║
║   • Ligolo-ng    : Pivoting avancé avec interface TUN     ║
║                                                           ║
║      POST-EXPLOITATION AVANCÉE                            ║
║   ─────────────────────────────────────────────────────   ║
║   • BloodHound   : Collecte de données Active Directory   ║
║   • Rubeus       : Attaques Kerberos (kerberoast, etc.)   ║
║   • Seatbelt     : Énumération Windows complète           ║
║                                                           ║
║      MODULES OPSEC                                        ║
║   ─────────────────────────────────────────────────────   ║
║   • Beacon Jitter : Gestion avancée des intervalles       ║
║   • Domain Fronting : Masquage des coms via CDN           ║
║   • Encryption   : Chiffrement AES/RSA/Fernet             ║
║   • Key Rotation : Rotation automatique des clés          ║
║                                                           ║
║      RAPPORTS AMÉLIORÉS                                   ║
║   ─────────────────────────────────────────────────────   ║
║   • Graphiques intégrés (barres, camemberts, courbes)     ║
║   • Templates multiples (professionnel, exécutif)         ║
║   • Export PDF avec mise en page professionnelle          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """, "green")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def show_command_help(self, command):
        """Affiche l'aide pour une commande spécifique en mode non-interactif"""
        
        help_texts = {
            'recon': """
RECONNAISSANCE - Aide détaillée
═════════════════════════════════

Description:
    Scan réseau utilisant Nmap, Rustscan et Masscan

Syntaxe:
    korex recon --target <IP/RANGE> [options]

Options:
    --target        IP ou range (ex: 192.168.1.1 ou 192.168.1.0/24)
    --ports         Ports à scanner (ex: 80,443 ou 1-1000)
    --quick         Scan rapide (top 100 ports)
    --full          Scan complet (tous les ports)
    --os-detection  Détection d'OS
    --output        Fichier de sortie

Exemples:
    korex recon --target 192.168.1.1
    korex recon --target 192.168.1.0/24 --quick
    korex recon --target 10.0.0.1 --ports 80,443,8080 --os-detection
            """,
            
            'payload': """
PAYLOAD FACTORY - Aide détaillée
═════════════════════════════════

Description:
    Générateur de RATs et backdoors multi-plateforme (msfvenom)

Syntaxe:
    korex payload --os <OS> --lhost <IP> --lport <PORT> [options]

Options:
    --os            Cible (windows, linux, android, macos)
    --arch          Architecture (x86, x64)
    --lhost         IP du listener
    --lport         Port du listener
    --type          Type (meterpreter, empire, custom)
    --obfuscate     Niveau (light, medium, heavy)
    --format        Format (exe, dll, ps1, py, raw, apk)
    --output        Fichier de sortie

Exemples:
    korex payload --os windows --lhost 10.0.0.1 --lport 4444
    korex payload --os linux --lhost 10.0.0.1 --lport 5555 --obfuscate heavy
    korex payload --os android --lhost 10.0.0.1 --lport 6666 --format apk
            """,
            
            'traditional': """
RATS TRADITIONNELS - Aide détaillée
════════════════════════════════════

Description:
    Génère des RATs style DarkComet, njRAT, NanoCore, Quasar

Syntaxe:
    korex traditional --template <template> --lhost <IP> --lport <PORT> [options]

Templates disponibles:
    darkcomet  → Style DarkComet
    njrat      → Style njRAT
    nanocore   → Style NanoCore
    quasar     → Style QuasarRAT

Options:
    --template     Template à utiliser
    --lhost        IP du serveur C2
    --lport        Port du serveur C2
    --mode         Mode (reverse ou bind)
    --mutex        Nom du mutex
    --persist      Méthode de persistence

Exemples:
    korex traditional --template darkcomet --lhost 10.0.0.1 --lport 5555
    korex traditional --template njrat --lhost 10.0.0.1 --lport 5556
            """,
            
            'sliver': """
SLIVER C2 - Aide détaillée
═══════════════════════════

Description:
    Intégration avec le framework C2 Sliver

Syntaxe:
    korex sliver --generate --os <os> --lhost <IP> --lport <PORT>
    korex sliver --list-sessions
    korex sliver --interact <session_id> [--command <cmd>]

Options:
    --generate      Générer un implant
    --os            OS cible (windows, linux, darwin)
    --lhost         IP du serveur
    --lport         Port du serveur
    --list-sessions Lister les sessions actives
    --interact      Interagir avec une session
    --command       Commande à exécuter

Exemples:
    korex sliver --generate --os windows --lhost 10.0.0.1 --lport 4444
    korex sliver --list-sessions
    korex sliver --interact 123456 --command whoami
            """,
            
            'chisel': """
CHISEL - Aide détaillée
═══════════════════════

Description:
    Tunnel TCP sur HTTP avec support SOCKS5

Syntaxe:
    korex chisel --server [--port <port>]
    korex chisel --client --server-ip <IP> [--port <port>]

Options:
    --server        Démarrer le serveur
    --port          Port du serveur (défaut: 8080)
    --client        Générer commande client
    --server-ip     IP du serveur

Exemples:
    korex chisel --server --port 8080
    korex chisel --client --server-ip 10.0.0.1 --port 8080
            """,
            
            'bloodhound': """
BLOODHOUND - Aide détaillée
═══════════════════════════

Description:
    Collecte de données Active Directory pour BloodHound

Syntaxe:
    korex bloodhound --sharphound --session <id>
    korex bloodhound --python --domain <domain> --username <user> --password <pass>

Options:
    --sharphound    Collecte via SharpHound (Windows)
    --session       ID de session
    --python        Collecte via BloodHound.py (Linux)
    --domain        Domaine
    --username      Nom d'utilisateur
    --password      Mot de passe

Exemples:
    korex bloodhound --sharphound --session MSF-01
    korex bloodhound --python --domain example.com --username admin --password pass
            """,
            
            'jitter': """
BEACON JITTER - Aide détaillée
═══════════════════════════════

Description:
    Configuration avancée du jitter pour les beacons

Syntaxe:
    korex jitter --generate --beacon-id <id>
    korex jitter --config
    korex jitter --set <key=value> [<key=value>...]

Options:
    --generate      Générer un intervalle
    --beacon-id     ID du beacon
    --config        Voir la configuration
    --set           Modifier des paramètres

Exemples:
    korex jitter --generate --beacon-id test
    korex jitter --config
    korex jitter --set base_interval=60 jitter_percent=20
            """,
            
            'encrypt': """
ENCRYPTION - Aide détaillée
═══════════════════════════

Description:
    Gestion du chiffrement des communications

Syntaxe:
    korex encrypt --generate-key
    korex encrypt --encrypt --data <data> [--key <key_id>]
    korex encrypt --decrypt --data <data> --key <key_id>

Options:
    --generate-key  Générer une nouvelle clé
    --encrypt       Chiffrer des données
    --decrypt       Déchiffrer des données
    --data          Données à traiter
    --key           ID de la clé

Exemples:
    korex encrypt --generate-key
    korex encrypt --encrypt --data "secret message"
    korex encrypt --decrypt --data <encrypted> --key sym_123
            """
        }
        
        print_color(help_texts.get(command, f"[!] Pas d'aide disponible pour '{command}'"), "cyan")