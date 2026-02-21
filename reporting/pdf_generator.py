#!/usr/bin/env python3
# Korex - Professional PDF Report Generator
# Version avec imports conditionnels

import os
import sys
import json
import base64
import tempfile
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import subprocess

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp, ensure_dir, human_readable_size
    from reporting.html_templates.chart_generator import ChartGenerator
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
    def human_readable_size(s): return f"{s} bytes"

# Imports conditionnels
try:
    from jinja2 import Template, Environment, FileSystemLoader
    JINJA_AVAILABLE = True
except ImportError:
    JINJA_AVAILABLE = False
    Template = None
    print_warning("jinja2 non installé, rapports limités")

try:
    import weasyprint
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    weasyprint = None
    print_warning("weasyprint non installé, rapports PDF désactivés")

class PDFGenerator:
    """
    Générateur de rapports PDF professionnels
    - Templates HTML avec Bootstrap
    - Graphiques intégrés
    - Mise en page professionnelle
    - Export PDF
    """
    
    def __init__(self):
        """Initialise le générateur PDF"""
        self.name = "PDF Report Generator"
        self.description = "Génération de rapports PDF professionnels"
        
        # Chemins
        self.config_dir = "/etc/korex/reporting"
        self.data_dir = "/usr/share/korex/data/reports"
        self.templates_dir = "/usr/share/korex/reporting/html_templates"
        self.output_dir = "/usr/share/korex/reports"
        self.logs_dir = f"{self.data_dir}/logs"
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        ensure_dir(self.templates_dir)
        ensure_dir(self.output_dir)
        ensure_dir(self.logs_dir)
        
        # Templates disponibles
        self.templates = {
            "professional": self._get_professional_template(),
            "executive": self._get_executive_template(),
            "technical": self._get_technical_template(),
            "simple": self._get_simple_template()
        }
        
        # Vérifier les dépendances
        self.jinja_available = JINJA_AVAILABLE
        self.weasyprint_available = WEASYPRINT_AVAILABLE
        
        # Générateur de graphiques
        self.chart_generator = ChartGenerator()
        
        # Statistiques
        self.stats = {
            "total_reports": 0,
            "pdf_generated": 0,
            "html_generated": 0,
            "errors": 0
        }
    
    def _get_professional_template(self) -> str:
        """Template professionnel complet"""
        return """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - Rapport de sécurité</title>
    <style>
        @page {
            size: A4;
            margin: 2.5cm 2cm 2.5cm 2cm;
            @top-center {
                content: "{{ title }}";
                font-family: Arial, sans-serif;
                font-size: 9pt;
                color: #666;
            }
            @bottom-right {
                content: "Page " counter(page) " sur " counter(pages);
                font-family: Arial, sans-serif;
                font-size: 9pt;
                color: #666;
            }
        }
        
        body {
            font-family: 'Arial', sans-serif;
            line-height: 1.6;
            color: #333;
            background: white;
        }
        
        .cover-page {
            text-align: center;
            margin-bottom: 3cm;
            page-break-after: always;
        }
        
        .cover-page h1 {
            font-size: 36pt;
            color: #2c3e50;
            margin-top: 5cm;
            margin-bottom: 1cm;
        }
        
        .cover-page h2 {
            font-size: 18pt;
            color: #7f8c8d;
            font-weight: normal;
        }
        
        .cover-page .date {
            font-size: 14pt;
            color: #95a5a6;
            margin-top: 3cm;
        }
        
        .cover-page .company {
            font-size: 16pt;
            color: #34495e;
            margin-top: 4cm;
            font-weight: bold;
        }
        
        .section-title {
            font-size: 24pt;
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-top: 40px;
            margin-bottom: 30px;
        }
        
        .subsection-title {
            font-size: 18pt;
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 20px;
        }
        
        .executive-summary {
            background-color: #f8f9fa;
            padding: 25px;
            border-radius: 8px;
            margin: 30px 0;
            border-left: 5px solid #3498db;
        }
        
        .stats-container {
            display: flex;
            justify-content: space-between;
            margin: 30px 0;
            page-break-inside: avoid;
        }
        
        .stat-box {
            flex: 1;
            margin: 0 10px;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            color: white;
        }
        
        .stat-critical { background: linear-gradient(135deg, #c0392b, #e74c3c); }
        .stat-high { background: linear-gradient(135deg, #d35400, #f39c12); }
        .stat-medium { background: linear-gradient(135deg, #2980b9, #3498db); }
        .stat-low { background: linear-gradient(135deg, #27ae60, #2ecc71); }
        
        .stat-number {
            font-size: 36pt;
            font-weight: bold;
            margin: 10px 0;
        }
        
        .stat-label {
            font-size: 12pt;
            opacity: 0.9;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 25px 0;
            page-break-inside: avoid;
        }
        
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
            padding: 12px;
            text-align: left;
        }
        
        td {
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }
        
        tr:nth-child(even) {
            background-color: #f8f9fa;
        }
        
        .severity-critical {
            background-color: #e74c3c;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            display: inline-block;
        }
        
        .severity-high {
            background-color: #f39c12;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            display: inline-block;
        }
        
        .severity-medium {
            background-color: #3498db;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            display: inline-block;
        }
        
        .severity-low {
            background-color: #2ecc71;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            display: inline-block;
        }
        
        .info-box {
            background-color: #d1ecf1;
            border: 1px solid #bee5eb;
            border-radius: 4px;
            padding: 15px;
            margin: 20px 0;
        }
        
        .warning-box {
            background-color: #fff3cd;
            border: 1px solid #ffeeba;
            border-radius: 4px;
            padding: 15px;
            margin: 20px 0;
        }
        
        .danger-box {
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 4px;
            padding: 15px;
            margin: 20px 0;
        }
        
        .chart-container {
            margin: 30px 0;
            text-align: center;
            page-break-inside: avoid;
        }
        
        .recommendation {
            background-color: #f8f9fa;
            border-left: 5px solid #27ae60;
            padding: 15px;
            margin: 15px 0;
        }
        
        .footer {
            text-align: center;
            color: #7f8c8d;
            font-size: 10pt;
            margin-top: 50px;
            page-break-after: always;
        }
        
        .signature {
            margin-top: 50px;
            border-top: 1px solid #ddd;
            padding-top: 20px;
        }
        
        .signature-line {
            display: inline-block;
            width: 200px;
            border-bottom: 1px solid #333;
            margin: 0 20px;
        }
        
        @media print {
            .page-break {
                page-break-before: always;
            }
        }
    </style>
</head>
<body>
    <!-- Page de garde -->
    <div class="cover-page">
        <h1>{{ title }}</h1>
        <h2>Rapport d'évaluation de sécurité</h2>
        <div class="date">{{ date }}</div>
        <div class="company">{{ company }}</div>
        <div style="margin-top: 3cm;">
            <p>Préparé par: {{ author }}</p>
            <p>Classification: {{ classification | default('Confidentiel') }}</p>
        </div>
    </div>
    
    <!-- Table des matières -->
    <div class="page-break">
        <h1 class="section-title">Table des matières</h1>
        <ul style="list-style: none; padding: 0;">
            {% for section in toc %}
            <li style="margin: 10px 0;">
                <a href="#{{ section.id }}">{{ section.title }}</a>
                <span style="float: right;">{{ section.page }}</span>
            </li>
            {% endfor %}
        </ul>
    </div>
    
    <!-- Résumé exécutif -->
    <div class="page-break" id="executive-summary">
        <h1 class="section-title">Résumé Exécutif</h1>
        
        <div class="executive-summary">
            <p>{{ executive_summary }}</p>
        </div>
        
        <div class="stats-container">
            <div class="stat-box stat-critical">
                <div class="stat-number">{{ stats.critical }}</div>
                <div class="stat-label">Critiques</div>
            </div>
            <div class="stat-box stat-high">
                <div class="stat-number">{{ stats.high }}</div>
                <div class="stat-label">Hautes</div>
            </div>
            <div class="stat-box stat-medium">
                <div class="stat-number">{{ stats.medium }}</div>
                <div class="stat-label">Moyennes</div>
            </div>
            <div class="stat-box stat-low">
                <div class="stat-number">{{ stats.low }}</div>
                <div class="stat-label">Basses</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h3>Répartition des vulnérabilités</h3>
            {{ charts.pie_chart }}
        </div>
        
        <h2 class="subsection-title">Synthèse des découvertes</h2>
        <ul>
            {% for finding in executive_findings %}
            <li>{{ finding }}</li>
            {% endfor %}
        </ul>
    </div>
    
    <!-- Informations générales -->
    <div class="page-break" id="general-info">
        <h1 class="section-title">Informations générales</h1>
        
        <table>
            <tr>
                <th>Propriété</th>
                <th>Valeur</th>
            </tr>
            <tr>
                <td>Date du test</td>
                <td>{{ test_date }}</td>
            </tr>
            <tr>
                <td>Durée du test</td>
                <td>{{ test_duration }}</td>
            </tr>
            <tr>
                <td>Périmètre</td>
                <td>{{ scope }}</td>
            </tr>
            <tr>
                <td>Méthodologie</td>
                <td>{{ methodology }}</td>
            </tr>
            <tr>
                <td>Outils utilisés</td>
                <td>{{ tools_used | join(', ') }}</td>
            </tr>
        </table>
        
        <div class="info-box">
            <strong>Note:</strong> Ce rapport a été généré automatiquement par Korex Framework.
            Les résultats doivent être interprétés par un professionnel qualifié.
        </div>
    </div>
    
    <!-- Découvertes détaillées -->
    <div class="page-break" id="findings">
        <h1 class="section-title">Découvertes détaillées</h1>
        
        {% for finding in findings %}
        <div class="finding" style="margin: 40px 0; page-break-inside: avoid;">
            <h2 class="subsection-title">{{ finding.title }}</h2>
            
            <table>
                <tr>
                    <th>Propriété</th>
                    <th>Détail</th>
                </tr>
                <tr>
                    <td>Sévérité</td>
                    <td>
                        <span class="severity-{{ finding.severity | lower }}">
                            {{ finding.severity }}
                        </span>
                    </td>
                </tr>
                <tr>
                    <td>CVSS Score</td>
                    <td>{{ finding.cvss }}</td>
                </tr>
                <tr>
                    <td>CVE</td>
                    <td>{{ finding.cve }}</td>
                </tr>
                <tr>
                    <td>Hôte</td>
                    <td>{{ finding.host }}</td>
                </tr>
                <tr>
                    <td>Port</td>
                    <td>{{ finding.port }}</td>
                </tr>
                <tr>
                    <td>Service</td>
                    <td>{{ finding.service }}</td>
                </tr>
            </table>
            
            <h3>Description</h3>
            <p>{{ finding.description }}</p>
            
            <h3>Preuve</h3>
            <pre style="background: #f4f4f4; padding: 15px; border-radius: 4px;">{{ finding.evidence }}</pre>
            
            <h3>Impact</h3>
            <p>{{ finding.impact }}</p>
            
            <h3>Recommandation</h3>
            <div class="recommendation">
                <p>{{ finding.recommendation }}</p>
            </div>
            
            {% if finding.references %}
            <h3>Références</h3>
            <ul>
                {% for ref in finding.references %}
                <li><a href="{{ ref }}">{{ ref }}</a></li>
                {% endfor %}
            </ul>
            {% endif %}
        </div>
        {% endfor %}
    </div>
    
    <!-- Sessions actives -->
    {% if sessions %}
    <div class="page-break" id="sessions">
        <h1 class="section-title">Sessions actives</h1>
        
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Framework</th>
                    <th>Hôte</th>
                    <th>Utilisateur</th>
                    <th>Dernière vue</th>
                </tr>
            </thead>
            <tbody>
                {% for session in sessions %}
                <tr>
                    <td>{{ session.id }}</td>
                    <td>{{ session.framework }}</td>
                    <td>{{ session.host }}</td>
                    <td>{{ session.user }}</td>
                    <td>{{ session.last_seen }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% endif %}
    
    <!-- Recommandations générales -->
    <div class="page-break" id="recommendations">
        <h1 class="section-title">Recommandations générales</h1>
        
        {% for category, recs in recommendations.items() %}
        <h2 class="subsection-title">{{ category }}</h2>
        <ul>
            {% for rec in recs %}
            <li>{{ rec }}</li>
            {% endfor %}
        </ul>
        {% endfor %}
    </div>
    
    <!-- Conclusion -->
    <div class="page-break" id="conclusion">
        <h1 class="section-title">Conclusion</h1>
        
        <p>{{ conclusion }}</p>
        
        <div class="signature">
            <p>Fait à {{ location }}, le {{ signature_date }}</p>
            <br><br>
            <div class="signature-line"></div>
            <p>{{ author }}</p>
            <p>{{ author_title }}</p>
        </div>
    </div>
    
    <!-- Annexe -->
    {% if appendix %}
    <div class="page-break" id="appendix">
        <h1 class="section-title">Annexe</h1>
        {{ appendix }}
    </div>
    {% endif %}
    
    <div class="footer">
        <p>Généré par Korex Framework v1.0 - {{ generation_date }}</p>
    </div>
</body>
</html>"""
    
    def _get_executive_template(self) -> str:
        """Template pour rapport exécutif (synthétique)"""
        return """<!DOCTYPE html>
<html>
<head>
    <title>{{ title }} - Rapport exécutif</title>
    <style>
        body { font-family: Arial; margin: 2cm; }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; }
        .stat-box { display: inline-block; width: 200px; padding: 20px; margin: 10px; color: white; text-align: center; }
        .critical { background: #c0392b; }
        .high { background: #e67e22; }
        .medium { background: #2980b9; }
        .low { background: #27ae60; }
    </style>
</head>
<body>
    <h1>{{ title }}</h1>
    <p>Date: {{ date }} | Auteur: {{ author }}</p>
    
    <h2>Résumé</h2>
    <p>{{ executive_summary }}</p>
    
    <h2>Statistiques</h2>
    <div>
        <div class="stat-box critical">{{ stats.critical }}<br>Critiques</div>
        <div class="stat-box high">{{ stats.high }}<br>Hautes</div>
        <div class="stat-box medium">{{ stats.medium }}<br>Moyennes</div>
        <div class="stat-box low">{{ stats.low }}<br>Basses</div>
    </div>
    
    <h2>Recommandations prioritaires</h2>
    <ul>
        {% for rec in critical_recommendations %}
        <li>{{ rec }}</li>
        {% endfor %}
    </ul>
</body>
</html>"""
    
    def _get_technical_template(self) -> str:
        """Template pour rapport technique (détaillé)"""
        return """<!DOCTYPE html>
<html>
<head>
    <title>{{ title }} - Rapport technique</title>
    <style>
        body { font-family: 'Courier New', monospace; margin: 1cm; }
        pre { background: #f4f4f4; padding: 10px; }
        .vuln { border-left: 3px solid #e74c3c; padding-left: 10px; margin: 20px 0; }
    </style>
</head>
<body>
    <h1>{{ title }} - Rapport technique</h1>
    
    {% for finding in findings %}
    <div class="vuln">
        <h3>{{ finding.title }} ({{ finding.severity }})</h3>
        <p><strong>Hôte:</strong> {{ finding.host }}:{{ finding.port }}</p>
        <p><strong>Description:</strong> {{ finding.description }}</p>
        <p><strong>Preuve:</strong></p>
        <pre>{{ finding.evidence }}</pre>
        <p><strong>Correctif:</strong> {{ finding.fix }}</p>
    </div>
    {% endfor %}
</body>
</html>"""
    
    def _get_simple_template(self) -> str:
        """Template simple"""
        return """<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial; margin: 1cm; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; }
        th { background: #4CAF50; color: white; }
    </style>
</head>
<body>
    <h1>{{ title }}</h1>
    <p>Date: {{ date }}</p>
    <p>Auteur: {{ author }}</p>
    
    <h2>Découvertes</h2>
    <table>
        <tr>
            <th>Hôte</th>
            <th>Port</th>
            <th>Vulnérabilité</th>
            <th>Sévérité</th>
        </tr>
        {% for finding in findings %}
        <tr>
            <td>{{ finding.host }}</td>
            <td>{{ finding.port }}</td>
            <td>{{ finding.title }}</td>
            <td>{{ finding.severity }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>"""
    
    def check_dependencies(self) -> Tuple[bool, bool]:
        """
        Vérifie les dépendances nécessaires
        
        Returns:
            Tuple[bool, bool]: (jinja2 disponible, weasyprint disponible)
        """
        return self.jinja_available, self.weasyprint_available
    
    def install_weasyprint(self) -> bool:
        """
        Installe WeasyPrint et ses dépendances
        
        Returns:
            bool: True si installation réussie
        """
        print_info("Installation de WeasyPrint...")
        
        try:
            # Dépendances système
            deps = [
                "python3-cairo",
                "python3-pango",
                "libpango-1.0-0",
                "libharfbuzz0b",
                "libffi-dev",
                "libcairo2"
            ]
            
            for dep in deps:
                subprocess.run(f"sudo apt install -y {dep}", shell=True)
            
            # Paquet Python
            subprocess.run("pip install weasyprint", shell=True)
            
            self.weasyprint_available = True
            print_success("WeasyPrint installé avec succès")
            return True
            
        except Exception as e:
            print_error(f"Échec installation WeasyPrint: {e}")
            return False
    
    def generate_html(self,
                     data: Dict[str, Any],
                     template_name: str = "professional",
                     output_file: Optional[str] = None) -> Optional[str]:
        """
        Génère un rapport HTML
        
        Args:
            data: Données du rapport
            template_name: Nom du template à utiliser
            output_file: Fichier de sortie
            
        Returns:
            Optional[str]: Chemin du fichier HTML
        """
        if not self.jinja_available:
            print_error("jinja2 n'est pas installé")
            print_info("Installation: pip install jinja2")
            return None
        
        if template_name not in self.templates:
            print_error(f"Template {template_name} non trouvé")
            template_name = "professional"
        
        # Préparer les données par défaut
        default_data = {
            "title": "Korex Security Assessment Report",
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "author": "Korex User",
            "company": "Korex Security",
            "classification": "Confidentiel",
            "stats": {"critical": 0, "high": 0, "medium": 0, "low": 0},
            "findings": [],
            "sessions": [],
            "toc": [],
            "executive_summary": "Aucune donnée disponible",
            "test_date": datetime.now().strftime("%Y-%m-%d"),
            "test_duration": "N/A",
            "scope": "Non défini",
            "methodology": "Automatisé avec Korex Framework",
            "tools_used": ["Korex", "Nmap", "Metasploit"],
            "recommendations": {},
            "conclusion": "Rapport généré automatiquement.",
            "location": "Siège social",
            "signature_date": datetime.now().strftime("%Y-%m-%d"),
            "author_title": "Analyste en sécurité",
            "generation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Fusionner avec les données fournies
        for key, value in default_data.items():
            if key not in data:
                data[key] = value
        
        # Ajouter les graphiques
        if 'charts' not in data:
            data['charts'] = {}
        
        if 'pie_chart' not in data['charts']:
            chart_data = {
                'labels': ['Critique', 'Haute', 'Moyenne', 'Basse'],
                'values': [
                    data['stats']['critical'],
                    data['stats']['high'],
                    data['stats']['medium'],
                    data['stats']['low']
                ]
            }
            data['charts']['pie_chart'] = self.chart_generator.generate_pie_chart_svg(
                chart_data['values'],
                chart_data['labels']
            )
        
        try:
            # Générer le HTML
            template = Template(self.templates[template_name])
            html_content = template.render(**data)
            
            # Sauvegarder
            if not output_file:
                timestamp = get_timestamp()
                output_file = f"{self.output_dir}/report_{timestamp}.html"
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.stats["html_generated"] += 1
            self.stats["total_reports"] += 1
            
            print_success(f"Rapport HTML généré: {output_file}")
            return output_file
            
        except Exception as e:
            self.stats["errors"] += 1
            print_error(f"Erreur génération HTML: {e}")
            return None
    
    def generate_pdf(self,
                    data: Dict[str, Any],
                    template_name: str = "professional",
                    output_file: Optional[str] = None) -> Optional[str]:
        """
        Génère un rapport PDF
        
        Args:
            data: Données du rapport
            template_name: Nom du template
            output_file: Fichier de sortie
            
        Returns:
            Optional[str]: Chemin du fichier PDF
        """
        if not self.weasyprint_available:
            print_error("WeasyPrint n'est pas installé")
            print_info("Installation: pip install weasyprint")
            return None
        
        # Générer d'abord le HTML
        html_file = self.generate_html(data, template_name)
        if not html_file:
            return None
        
        # Générer le PDF
        if not output_file:
            output_file = html_file.replace('.html', '.pdf')
        
        try:
            weasyprint.HTML(html_file).write_pdf(output_file)
            
            self.stats["pdf_generated"] += 1
            
            print_success(f"Rapport PDF généré: {output_file}")
            return output_file
            
        except Exception as e:
            self.stats["errors"] += 1
            print_error(f"Erreur génération PDF: {e}")
            return None
    
    def generate_from_template(self,
                              template_file: str,
                              data: Dict[str, Any],
                              output_format: str = "pdf") -> Optional[str]:
        """
        Génère un rapport à partir d'un fichier template personnalisé
        
        Args:
            template_file: Chemin du fichier template HTML
            data: Données du rapport
            output_format: pdf ou html
            
        Returns:
            Optional[str]: Chemin du fichier généré
        """
        if not os.path.exists(template_file):
            print_error(f"Template non trouvé: {template_file}")
            return None
        
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Sauvegarder temporairement le template
            template_name = f"custom_{get_timestamp()}"
            self.templates[template_name] = template_content
            
            if output_format.lower() == "pdf":
                return self.generate_pdf(data, template_name)
            else:
                return self.generate_html(data, template_name)
                
        except Exception as e:
            print_error(f"Erreur: {e}")
            return None
    
    def list_templates(self) -> List[str]:
        """Liste les templates disponibles"""
        return list(self.templates.keys())
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques"""
        return self.stats.copy()
    
    def display_menu(self):
        """Affiche le menu interactif"""
        print_info("""
╔═══════════════════════════════════════════════╗
║              PDF REPORT GENERATOR             ║
╠═══════════════════════════════════════════════╣
║                                               ║
║  [1] Générer rapport HTML                     ║
║  [2] Générer rapport PDF                      ║
║  [3] Générer à partir d'un template           ║
║  [4] Voir les templates disponibles           ║
║  [5] Installer WeasyPrint                     ║
║  [6] Vérifier les dépendances                 ║
║  [7] Statistiques                             ║
║  [0] Quitter                                  ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        
        choice = input("Choix: ").strip()
        
        if choice == "1":
            title = input("Titre du rapport: ").strip()
            template = input(f"Template {self.list_templates()}: ").strip() or "professional"
            
            data = {
                "title": title,
                "stats": {
                    "critical": 5,
                    "high": 10,
                    "medium": 15,
                    "low": 20
                },
                "findings": [
                    {
                        "title": "Exemple de vulnérabilité critique",
                        "severity": "critical",
                        "host": "192.168.1.100",
                        "port": 445,
                        "description": "Description de la vulnérabilité"
                    }
                ]
            }
            
            self.generate_html(data, template)
        
        elif choice == "2":
            title = input("Titre du rapport: ").strip()
            template = input(f"Template {self.list_templates()}: ").strip() or "professional"
            
            data = {
                "title": title,
                "stats": {
                    "critical": 5,
                    "high": 10,
                    "medium": 15,
                    "low": 20
                }
            }
            
            self.generate_pdf(data, template)
        
        elif choice == "3":
            template_file = input("Chemin du template: ").strip()
            title = input("Titre du rapport: ").strip()
            fmt = input("Format (pdf/html) [pdf]: ").strip() or "pdf"
            
            data = {"title": title}
            self.generate_from_template(template_file, data, fmt)
        
        elif choice == "4":
            templates = self.list_templates()
            print_info("\nTemplates disponibles:")
            for t in templates:
                print(f"  • {t}")
        
        elif choice == "5":
            self.install_weasyprint()
        
        elif choice == "6":
            jinja, weasy = self.check_dependencies()
            print_info(f"jinja2: {'✅' if jinja else '❌'}")
            print_info(f"weasyprint: {'✅' if weasy else '❌'}")
        
        elif choice == "7":
            stats = self.get_stats()
            print_info("\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")


# Point d'entrée pour test
if __name__ == "__main__":
    generator = PDFGenerator()
    generator.display_menu()