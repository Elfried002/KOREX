#!/usr/bin/env python3
# Korex - Report Engine Module

import os
import sys
import json
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional
import subprocess

from utils.ascii_art import (
    show_module_banner,
    print_color,
    print_success,
    print_error,
    print_info,
    print_warning,
    clear_screen
)
from utils.helpers import (
    ensure_dir,
    get_timestamp,
    dict_to_json
)
from utils.logger import get_logger
from core.config_manager import ConfigManager
from core.session import SessionManager

try:
    from jinja2 import Template
    JINJA_AVAILABLE = True
except ImportError:
    JINJA_AVAILABLE = False
    print_warning("jinja2 non installé, rapports HTML limités")

class ReportEngine:
    """
    Générateur de rapports professionnels
    HTML, PDF, TXT, JSON
    """
    
    def __init__(self):
        """Initialisation du générateur de rapports"""
        self.config = ConfigManager()
        self.session_manager = SessionManager()
        self.logger = get_logger()
        self.name = "Report Engine"
        self.description = "Génération de rapports professionnels"
        
        # Répertoire de rapports
        self.report_dir = ensure_dir(self.config.get('PATHS', 'report_dir'))
        
        # Données du rapport
        self.report_data = {
            'title': 'Korex Assessment Report',
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'author': self.config.get('REPORT', 'default_author', 'Korex User'),
            'company': self.config.get('REPORT', 'default_company', 'Pentest Team'),
            'target': '',
            'summary': '',
            'recon': [],
            'payloads': [],
            'sessions': [],
            'exploits': [],
            'credentials': [],
            'recommendations': []
        }
        
        # Template HTML par défaut
        self.html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }
        h1 { color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }
        h2 { color: #4CAF50; margin-top: 30px; }
        table { width: 100%%; border-collapse: collapse; margin: 20px 0; }
        th { background: #4CAF50; color: white; padding: 12px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f5f5f5; }
        .critical { color: #f44336; font-weight: bold; }
        .high { color: #ff9800; font-weight: bold; }
        .medium { color: #2196F3; font-weight: bold; }
        .low { color: #4CAF50; font-weight: bold; }
        .info { background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .warning { background: #fff3e0; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .footer { margin-top: 50px; text-align: center; color: #777; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <p><strong>Date:</strong> {{ date }}</p>
        <p><strong>Auteur:</strong> {{ author }}</p>
        <p><strong>Société:</strong> {{ company }}</p>
        
        {% if target %}
        <div class="info">
            <h3>Cible</h3>
            <p>{{ target }}</p>
        </div>
        {% endif %}
        
        {% if summary %}
        <h2>Résumé Exécutif</h2>
        <p>{{ summary }}</p>
        {% endif %}
        
        {% if recon %}
        <h2>Reconnaissance</h2>
        <table>
            <tr>
                <th>Hôte</th>
                <th>Ports ouverts</th>
                <th>Services</th>
            </tr>
            {% for host in recon %}
            <tr>
                <td>{{ host.ip }}</td>
                <td>{{ host.ports|join(', ') }}</td>
                <td>{{ host.services|join(', ') }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
        
        {% if sessions %}
        <h2>Sessions Actives</h2>
        <table>
            <tr>
                <th>ID</th>
                <th>Framework</th>
                <th>Cible</th>
                <th>Utilisateur</th>
            </tr>
            {% for session in sessions %}
            <tr>
                <td>{{ session.id }}</td>
                <td>{{ session.framework }}</td>
                <td>{{ session.host }}</td>
                <td>{{ session.user }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
        
        {% if credentials %}
        <h2>Credentials</h2>
        <table>
            <tr>
                <th>Source</th>
                <th>Username</th>
                <th>Password/Hash</th>
            </tr>
            {% for cred in credentials %}
            <tr>
                <td>{{ cred.source }}</td>
                <td>{{ cred.username }}</td>
                <td>{{ cred.secret }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
        
        {% if recommendations %}
        <h2>Recommandations</h2>
        <ul>
            {% for rec in recommendations %}
            <li>{{ rec }}</li>
            {% endfor %}
        </ul>
        {% endif %}
        
        <div class="footer">
            <p>Généré par Korex - Advanced Offensive Framework</p>
        </div>
    </div>
</body>
</html>
        """
    
    def run(self):
        """Point d'entrée principal en mode interactif"""
        clear_screen()
        show_module_banner('report')
        
        while True:
            self.show_menu()
            choice = input("\nReport > ").strip().lower()
            
            if choice in ['back', 'b', '0']:
                break
            elif choice in ['1', 'create']:
                self.create_report_interactive()
            elif choice in ['2', 'list']:
                self.list_reports()
            elif choice in ['3', 'view']:
                self.view_report()
            elif choice in ['4', 'data']:
                self.collect_data()
            elif choice in ['help', 'h']:
                self.show_help()
            else:
                print_error(f"Option invalide: {choice}")
    
    def show_menu(self):
        """Affiche le menu du module"""
        print_color("""
     ═══════════════════════════════════════════════
                    REPORT ENGINE MENU              
     ═══════════════════════════════════════════════
                                                    
       [1] 📝 Créer un rapport                      
       [2] 📋 Voir les rapports existants           
       [3] 👁️ Visualiser un rapport                
       [4] 📊 Collecter les données automatiquement 
                                                    
       [0] 🔙 Retour                                 
       [help] ❓ Aide                                
                                                    
     ═══════════════════════════════════════════════
        """, "blue")
    
    def create_report_interactive(self):
        """Crée un rapport en mode interactif"""
        print_info("Création d'un nouveau rapport")
        
        # Titre
        title = input("Titre du rapport [Korex Assessment]: ").strip()
        if title:
            self.report_data['title'] = title
        
        # Auteur
        author = input(f"Auteur [{self.report_data['author']}]: ").strip()
        if author:
            self.report_data['author'] = author
        
        # Cible
        target = input("Cible de l'engagement: ").strip()
        if target:
            self.report_data['target'] = target
        
        # Résumé
        print_info("Résumé exécutif (plusieurs lignes, ligne vide pour terminer):")
        summary_lines = []
        while True:
            line = input()
            if not line:
                break
            summary_lines.append(line)
        self.report_data['summary'] = ' '.join(summary_lines)
        
        # Format
        print_info("Format du rapport:")
        print("  [1] HTML")
        print("  [2] PDF (nécessite weasyprint)")
        print("  [3] TXT")
        print("  [4] JSON")
        
        format_choice = input("Choix [1]: ").strip() or "1"
        
        # Générer
        timestamp = get_timestamp()
        filename = f"korex_report_{timestamp}"
        
        if format_choice == "1":
            self.generate_html(f"{filename}.html")
        elif format_choice == "2":
            self.generate_pdf(f"{filename}.pdf")
        elif format_choice == "3":
            self.generate_txt(f"{filename}.txt")
        elif format_choice == "4":
            self.generate_json(f"{filename}.json")
    
    def collect_data(self):
        """Collecte automatiquement les données"""
        print_info("Collecte automatique des données...")
        
        # Collecter les sessions
        sessions = self.session_manager.get_all_sessions()
        self.report_data['sessions'] = []
        
        for session in sessions:
            self.report_data['sessions'].append({
                'id': session.get('id', 'N/A'),
                'framework': session.get('framework', 'unknown'),
                'host': session.get('host', 'unknown'),
                'user': session.get('user', 'unknown'),
                'info': session.get('info', 'N/A')
            })
        
        print_success(f"{len(sessions)} sessions collectées")
        
        # Chercher des credentials dans loot
        loot_dir = self.config.get('PATHS', 'loot_dir')
        if os.path.exists(loot_dir):
            cred_files = [f for f in os.listdir(loot_dir) if 'creds' in f or 'credentials' in f]
            for cf in cred_files[:5]:  # Limiter
                try:
                    with open(os.path.join(loot_dir, cf), 'r') as f:
                        content = f.read()
                        # Parsing simple (à améliorer)
                        self.report_data['credentials'].append({
                            'source': cf,
                            'username': 'see file',
                            'secret': 'see file'
                        })
                except:
                    pass
        
        print_success("Données collectées")
    
    def generate_html(self, filename: str):
        """
        Génère un rapport HTML
        
        Args:
            filename (str): Nom du fichier
        """
        output_path = os.path.join(self.report_dir, filename)
        
        if not JINJA_AVAILABLE:
            print_error("jinja2 non installé. Installez avec: pip install jinja2")
            return
        
        try:
            from jinja2 import Template
            
            template = Template(self.html_template)
            html_content = template.render(**self.report_data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print_success(f"Rapport HTML généré: {output_path}")
            
            # Ouvrir automatiquement
            open_file = input("Ouvrir le rapport? (y/N): ").lower()
            if open_file == 'y':
                self.open_report(output_path)
        
        except Exception as e:
            print_error(f"Erreur génération HTML: {e}")
    
    def generate_pdf(self, filename: str):
        """
        Génère un rapport PDF
        
        Args:
            filename (str): Nom du fichier
        """
        # D'abord générer HTML
        html_file = os.path.join(self.report_dir, "temp.html")
        self.generate_html(html_file)
        
        # Convertir en PDF
        output_path = os.path.join(self.report_dir, filename)
        
        try:
            # Utiliser weasyprint
            import weasyprint
            weasyprint.HTML(html_file).write_pdf(output_path)
            
            # Nettoyer
            if os.path.exists(html_file):
                os.remove(html_file)
            
            print_success(f"Rapport PDF généré: {output_path}")
        
        except ImportError:
            print_error("weasyprint non installé. Installez avec: pip install weasyprint")
        except Exception as e:
            print_error(f"Erreur génération PDF: {e}")
    
    def generate_txt(self, filename: str):
        """
        Génère un rapport texte
        
        Args:
            filename (str): Nom du fichier
        """
        output_path = os.path.join(self.report_dir, filename)
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write(f"{self.report_data['title']}\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Date: {self.report_data['date']}\n")
                f.write(f"Auteur: {self.report_data['author']}\n")
                f.write(f"Société: {self.report_data['company']}\n\n")
                
                if self.report_data['target']:
                    f.write(f"Cible: {self.report_data['target']}\n\n")
                
                if self.report_data['summary']:
                    f.write("RÉSUMÉ EXÉCUTIF\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"{self.report_data['summary']}\n\n")
                
                if self.report_data['sessions']:
                    f.write("SESSIONS ACTIVES\n")
                    f.write("-" * 40 + "\n")
                    for s in self.report_data['sessions']:
                        f.write(f"  • {s['id']}: {s['host']} ({s['framework']})\n")
                    f.write("\n")
                
                if self.report_data['credentials']:
                    f.write("CREDENTIALS\n")
                    f.write("-" * 40 + "\n")
                    for c in self.report_data['credentials']:
                        f.write(f"  • {c['source']}\n")
                    f.write("\n")
            
            print_success(f"Rapport texte généré: {output_path}")
        
        except Exception as e:
            print_error(f"Erreur génération TXT: {e}")
    
    def generate_json(self, filename: str):
        """
        Génère un rapport JSON
        
        Args:
            filename (str): Nom du fichier
        """
        output_path = os.path.join(self.report_dir, filename)
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.report_data, f, indent=2, default=str)
            
            print_success(f"Rapport JSON généré: {output_path}")
        
        except Exception as e:
            print_error(f"Erreur génération JSON: {e}")
    
    def list_reports(self):
        """Liste les rapports générés"""
        files = []
        for f in os.listdir(self.report_dir):
            if f.endswith(('.html', '.pdf', '.txt', '.json')):
                filepath = os.path.join(self.report_dir, f)
                size = os.path.getsize(filepath)
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                files.append((f, size, mtime))
        
        if not files:
            print_warning("Aucun rapport trouvé")
            return
        
        # Trier par date
        files.sort(key=lambda x: x[2], reverse=True)
        
        print_color("\n📋 RAPPORTS DISPONIBLES:", "cyan", True)
        print("-" * 60)
        
        for i, (f, size, mtime) in enumerate(files, 1):
            size_str = f"{size/1024:.1f} KB"
            print(f"  [{i}] {f} ({size_str}) - {mtime.strftime('%Y-%m-%d %H:%M')}")
    
    def view_report(self):
        """Visualise un rapport"""
        self.list_reports()
        
        choice = input("\nNuméro du rapport à visualiser (0 pour quitter): ").strip()
        
        try:
            idx = int(choice) - 1
            
            files = [f for f in os.listdir(self.report_dir) 
                    if f.endswith(('.html', '.pdf', '.txt', '.json'))]
            files.sort(reverse=True)
            
            if 0 <= idx < len(files):
                filepath = os.path.join(self.report_dir, files[idx])
                self.open_report(filepath)
            else:
                print_error("Numéro invalide")
        
        except ValueError:
            pass
    
    def open_report(self, filepath: str):
        """
        Ouvre un rapport avec l'application par défaut
        
        Args:
            filepath (str): Chemin du fichier
        """
        try:
            if sys.platform == 'win32':
                os.startfile(filepath)
            elif sys.platform == 'darwin':
                subprocess.run(['open', filepath])
            else:  # Linux
                subprocess.run(['xdg-open', filepath])
        except Exception as e:
            print_error(f"Impossible d'ouvrir le fichier: {e}")
            print_info(f"Chemin: {filepath}")
    
    def show_help(self):
        """Affiche l'aide du module"""
        print_color("""
    REPORT ENGINE - AIDE
    ═════════════════════

    Commandes disponibles:
      create    → Créer un nouveau rapport
      list      → Voir les rapports existants
      view      → Visualiser un rapport
      data      → Collecter automatiquement les données
      back      → Retour au menu principal
      help      → Cette aide

    Formats supportés:
      • HTML (avec jinja2)
      • PDF (avec weasyprint)
      • TXT (texte simple)
      • JSON (données brutes)

    Données incluses:
      • Sessions actives
      • Credentials trouvés
      • Résultats de scans
      • Logs d'exploitation

    Exemples:
      • Créer rapport: create → remplir les infos
      • Collecter données: data → puis create
        """, "yellow")
    
    def run_command_mode(self, args: List[str]):
        """
        Mode commande unique
        
        Args:
            args (List[str]): Arguments de la ligne de commande
        """
        parser = argparse.ArgumentParser(description='Générateur de rapports')
        parser.add_argument('--format', choices=['html', 'pdf', 'txt', 'json'], default='html')
        parser.add_argument('--output', help='Fichier de sortie')
        parser.add_argument('--title', help='Titre du rapport')
        parser.add_argument('--author', help='Auteur du rapport')
        parser.add_argument('--target', help='Cible de l\'engagement')
        parser.add_argument('--collect', action='store_true', help='Collecter les données automatiquement')
        
        try:
            parsed = parser.parse_args(args)
            
            if parsed.collect:
                self.collect_data()
            
            if parsed.title:
                self.report_data['title'] = parsed.title
            if parsed.author:
                self.report_data['author'] = parsed.author
            if parsed.target:
                self.report_data['target'] = parsed.target
            
            filename = parsed.output or f"korex_report_{get_timestamp()}.{parsed.format}"
            
            if parsed.format == 'html':
                self.generate_html(filename)
            elif parsed.format == 'pdf':
                self.generate_pdf(filename)
            elif parsed.format == 'txt':
                self.generate_txt(filename)
            elif parsed.format == 'json':
                self.generate_json(filename)
        
        except SystemExit:
            pass
        except Exception as e:
            print_error(f"Erreur: {e}")


# Instance globale
_report = None

def run():
    """Point d'entrée pour le module"""
    global _report
    if _report is None:
        _report = ReportEngine()
    _report.run()

def run_command_mode(args):
    """Mode commande unique"""
    global _report
    if _report is None:
        _report = ReportEngine()
    _report.run_command_mode(args)