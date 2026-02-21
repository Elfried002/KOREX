#!/usr/bin/env python3
# Korex - Chart Generator for Reports
# Génération de graphiques pour les rapports

import os
import sys
import json
import base64
import math
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

# Ajouter le chemin Korex
KOREX_PATH = "/usr/share/korex"
if os.path.exists(KOREX_PATH):
    sys.path.insert(0, KOREX_PATH)

try:
    from utils.ascii_art import print_success, print_error, print_info, print_warning
    from utils.helpers import get_timestamp, ensure_dir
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

class ChartGenerator:
    """
    Générateur de graphiques pour les rapports
    - Graphiques en barres
    - Camemberts
    - Courbes d'évolution
    - Heatmaps
    """
    
    def __init__(self):
        """Initialise le générateur de graphiques"""
        self.name = "Chart Generator"
        self.description = "Génération de graphiques pour rapports"
        
        # Configuration
        self.config_dir = "/etc/korex/charts"
        self.data_dir = "/usr/share/korex/data/charts"
        self.output_dir = f"{self.data_dir}/generated"
        
        # Couleurs
        self.colors = {
            "primary": "#3498db",
            "success": "#2ecc71",
            "warning": "#f39c12",
            "danger": "#e74c3c",
            "info": "#3498db",
            "dark": "#34495e",
            "light": "#ecf0f1",
            
            "severity": {
                "critical": "#e74c3c",
                "high": "#f39c12",
                "medium": "#3498db",
                "low": "#2ecc71",
                "info": "#95a5a6"
            },
            
            "gradient": [
                "#3498db", "#2ecc71", "#f39c12", "#e74c3c",
                "#9b59b6", "#1abc9c", "#e67e22", "#c0392b"
            ]
        }
        
        # Créer les répertoires
        ensure_dir(self.config_dir)
        ensure_dir(self.data_dir)
        ensure_dir(self.output_dir)
    
    def generate_bar_chart_svg(self,
                               values: List[float],
                               labels: List[str],
                               title: str = "",
                               width: int = 600,
                               height: int = 400,
                               colors: Optional[List[str]] = None) -> str:
        """
        Génère un graphique en barres au format SVG
        
        Args:
            values: Liste des valeurs
            labels: Liste des étiquettes
            title: Titre du graphique
            width: Largeur
            height: Hauteur
            colors: Couleurs personnalisées
            
        Returns:
            str: Code SVG
        """
        if not values or not labels:
            return "<!-- Pas de données -->"
        
        n = len(values)
        max_val = max(values) if values else 1
        bar_width = (width - 100) / n
        spacing = 10
        
        if not colors:
            colors = self.colors["gradient"] * (n // len(self.colors["gradient"]) + 1)
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{width/2}" y="30" font-family="Arial" font-size="16" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
    
    <!-- Axes -->
    <line x1="50" y1="{height-50}" x2="{width-50}" y2="{height-50}" 
          stroke="#333" stroke-width="2" />
    <line x1="50" y1="{height-50}" x2="50" y2="50" 
          stroke="#333" stroke-width="2" />
    
    <!-- Barres -->
'''
        
        for i, (value, label) in enumerate(zip(values, labels)):
            x = 50 + i * (bar_width + spacing) + spacing
            bar_height = (value / max_val) * (height - 150)
            y = height - 50 - bar_height
            
            color = colors[i % len(colors)]
            
            svg += f'''
    <!-- Barre {i+1} -->
    <rect x="{x}" y="{y}" width="{bar_width}" height="{bar_height}" 
          fill="{color}" opacity="0.8">
        <title>{label}: {value}</title>
    </rect>
    
    <!-- Étiquette -->
    <text x="{x + bar_width/2}" y="{height-30}" font-family="Arial" 
          font-size="10" text-anchor="middle" fill="#666">
        {label}
    </text>
    
    <!-- Valeur -->
    <text x="{x + bar_width/2}" y="{y-5}" font-family="Arial" 
          font-size="10" font-weight="bold" text-anchor="middle" fill="#333">
        {value}
    </text>
'''
        
        svg += '''
    <!-- Légende -->
    <text x="{width-100}" y="50" font-family="Arial" font-size="12" fill="#666">
        Max: {max_val}
    </text>
</svg>'''
        
        return svg
    
    def generate_pie_chart_svg(self,
                              values: List[float],
                              labels: List[str],
                              title: str = "",
                              size: int = 400,
                              colors: Optional[List[str]] = None) -> str:
        """
        Génère un camembert au format SVG
        
        Args:
            values: Liste des valeurs
            labels: Liste des étiquettes
            title: Titre du graphique
            size: Taille du cercle
            colors: Couleurs personnalisées
            
        Returns:
            str: Code SVG
        """
        if not values or not labels:
            return "<!-- Pas de données -->"
        
        total = sum(values)
        if total == 0:
            return "<!-- Total nul -->"
        
        center_x = size / 2
        center_y = size / 2
        radius = size * 0.35
        
        if not colors:
            colors = self.colors["gradient"] * (len(values) // len(self.colors["gradient"]) + 1)
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{size}" height="{size + 100}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{size/2}" y="30" font-family="Arial" font-size="16" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
'''
        
        # Calculer les angles
        start_angle = 0
        legend_x = 50
        legend_y = size + 20
        
        for i, (value, label) in enumerate(zip(values, labels)):
            angle = (value / total) * 360
            end_angle = start_angle + angle
            
            # Convertir en radians
            start_rad = math.radians(start_angle - 90)
            end_rad = math.radians(end_angle - 90)
            
            # Calculer les points
            x1 = center_x + radius * math.cos(start_rad)
            y1 = center_y + radius * math.sin(start_rad)
            x2 = center_x + radius * math.cos(end_rad)
            y2 = center_y + radius * math.sin(end_rad)
            
            # Déterminer le grand arc
            large_arc = 1 if angle > 180 else 0
            
            color = colors[i % len(colors)]
            
            svg += f'''
    <!-- Segment {i+1} -->
    <path d="M {center_x} {center_y} L {x1} {y1} A {radius} {radius} 0 {large_arc} 1 {x2} {y2} Z" 
          fill="{color}" stroke="white" stroke-width="2">
        <title>{label}: {value} ({value/total*100:.1f}%)</title>
    </path>
'''
            
            # Légende
            percentage = value / total * 100
            svg += f'''
    <!-- Légende {i+1} -->
    <rect x="{legend_x}" y="{legend_y + i*25}" width="15" height="15" fill="{color}" />
    <text x="{legend_x + 20}" y="{legend_y + i*25 + 12}" font-family="Arial" 
          font-size="12" fill="#333">
        {label}: {value} ({percentage:.1f}%)
    </text>
'''
            
            start_angle = end_angle
        
        svg += f'''
    <!-- Total -->
    <text x="{size/2}" y="{size-20}" font-family="Arial" font-size="14" 
          font-weight="bold" text-anchor="middle" fill="#666">
        Total: {total}
    </text>
</svg>'''
        
        return svg
    
    def generate_line_chart_svg(self,
                               series: Dict[str, List[float]],
                               x_labels: List[str],
                               title: str = "",
                               width: int = 600,
                               height: int = 400) -> str:
        """
        Génère un graphique en lignes (courbes) au format SVG
        
        Args:
            series: Dictionnaire {nom_série: [valeurs]}
            x_labels: Étiquettes de l'axe X
            title: Titre du graphique
            width: Largeur
            height: Hauteur
            
        Returns:
            str: Code SVG
        """
        if not series or not x_labels:
            return "<!-- Pas de données -->"
        
        # Trouver la valeur max
        max_val = 0
        for values in series.values():
            max_val = max(max_val, max(values) if values else 0)
        
        if max_val == 0:
            max_val = 1
        
        n_points = len(x_labels)
        point_spacing = (width - 100) / (n_points - 1) if n_points > 1 else 0
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{width/2}" y="30" font-family="Arial" font-size="16" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
    
    <!-- Axes -->
    <line x1="50" y1="{height-50}" x2="{width-50}" y2="{height-50}" 
          stroke="#333" stroke-width="2" />
    <line x1="50" y1="{height-50}" x2="50" y2="50" 
          stroke="#333" stroke-width="2" />
    
    <!-- Grille horizontale -->
'''
        
        # Grille
        for i in range(0, 6):
            y = height - 50 - i * ((height - 100) / 5)
            value = i * (max_val / 5)
            svg += f'''
    <line x1="50" y1="{y}" x2="{width-50}" y2="{y}" stroke="#ddd" stroke-width="1" />
    <text x="40" y="{y+5}" font-family="Arial" font-size="9" text-anchor="end" fill="#999">
        {value:.0f}
    </text>
'''
        
        # Dessiner les courbes
        colors = self.colors["gradient"]
        
        for idx, (series_name, values) in enumerate(series.items()):
            color = colors[idx % len(colors)]
            
            # Générer les points
            points = []
            for i, val in enumerate(values):
                x = 50 + i * point_spacing
                y = height - 50 - (val / max_val) * (height - 100)
                points.append((x, y))
            
            if len(points) > 1:
                # Tracer la ligne
                path_data = f"M {points[0][0]} {points[0][1]}"
                for x, y in points[1:]:
                    path_data += f" L {x} {y}"
                
                svg += f'''
    <!-- Courbe {series_name} -->
    <path d="{path_data}" stroke="{color}" stroke-width="2" fill="none" />
'''
                
                # Points
                for x, y in points:
                    svg += f'''
    <circle cx="{x}" cy="{y}" r="4" fill="{color}" stroke="white" stroke-width="2">
        <title>{series_name}: {values[points.index((x, y))]}</title>
    </circle>
'''
        
        # Étiquettes X
        for i, label in enumerate(x_labels):
            x = 50 + i * point_spacing
            svg += f'''
    <text x="{x}" y="{height-30}" font-family="Arial" font-size="10" 
          text-anchor="middle" fill="#666">
        {label}
    </text>
'''
        
        # Légende
        legend_y = 50
        for idx, series_name in enumerate(series.keys()):
            color = colors[idx % len(colors)]
            svg += f'''
    <rect x="{width-150}" y="{legend_y + idx*25}" width="15" height="15" fill="{color}" />
    <text x="{width-130}" y="{legend_y + idx*25 + 12}" font-family="Arial" 
          font-size="12" fill="#333">
        {series_name}
    </text>
'''
        
        svg += '</svg>'
        return svg
    
    def generate_heatmap_svg(self,
                            matrix: List[List[float]],
                            row_labels: List[str],
                            col_labels: List[str],
                            title: str = "",
                            cell_size: int = 40) -> str:
        """
        Génère une heatmap au format SVG
        
        Args:
            matrix: Matrice de valeurs
            row_labels: Étiquettes des lignes
            col_labels: Étiquettes des colonnes
            title: Titre
            cell_size: Taille des cellules
            
        Returns:
            str: Code SVG
        """
        if not matrix or not row_labels or not col_labels:
            return "<!-- Pas de données -->"
        
        rows = len(matrix)
        cols = len(matrix[0])
        
        width = cols * cell_size + 150
        height = rows * cell_size + 100
        
        # Trouver min/max
        all_values = [val for row in matrix for val in row]
        min_val = min(all_values) if all_values else 0
        max_val = max(all_values) if all_values else 1
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{width/2}" y="30" font-family="Arial" font-size="16" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
'''
        
        # Dessiner les cellules
        for i in range(rows):
            for j in range(cols):
                x = 50 + j * cell_size
                y = 50 + i * cell_size
                value = matrix[i][j]
                
                # Calculer la couleur (dégradé bleu -> rouge)
                normalized = (value - min_val) / (max_val - min_val) if max_val > min_val else 0.5
                r = int(255 * normalized)
                b = int(255 * (1 - normalized))
                color = f"rgb({r}, 100, {b})"
                
                svg += f'''
    <rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" 
          fill="{color}" stroke="white" stroke-width="1">
        <title>{row_labels[i]} / {col_labels[j]}: {value}</title>
    </rect>
    
    <text x="{x + cell_size/2}" y="{y + cell_size/2}" font-family="Arial" 
          font-size="10" text-anchor="middle" dominant-baseline="middle" 
          fill="white" font-weight="bold">
        {value}
    </text>
'''
        
        # Étiquettes des colonnes
        for j, label in enumerate(col_labels):
            x = 50 + j * cell_size + cell_size/2
            svg += f'''
    <text x="{x}" y="40" font-family="Arial" font-size="10" 
          text-anchor="middle" fill="#333" font-weight="bold">
        {label}
    </text>
'''
        
        # Étiquettes des lignes
        for i, label in enumerate(row_labels):
            y = 50 + i * cell_size + cell_size/2
            svg += f'''
    <text x="40" y="{y}" font-family="Arial" font-size="10" 
          text-anchor="end" dominant-baseline="middle" fill="#333" font-weight="bold">
        {label}
    </text>
'''
        
        # Légende des couleurs
        legend_x = width - 100
        legend_y = 50
        
        for i in range(10):
            y = legend_y + i * 15
            normalized = i / 9
            r = int(255 * normalized)
            b = int(255 * (1 - normalized))
            color = f"rgb({r}, 100, {b})"
            
            svg += f'''
    <rect x="{legend_x}" y="{y}" width="15" height="15" fill="{color}" />
    <text x="{legend_x + 20}" y="{y + 12}" font-family="Arial" font-size="10" fill="#333">
        {min_val + normalized * (max_val - min_val):.1f}
    </text>
'''
        
        svg += '</svg>'
        return svg
    
    def generate_donut_chart_svg(self,
                                 values: List[float],
                                 labels: List[str],
                                 title: str = "",
                                 size: int = 400,
                                 hole_size: float = 0.6) -> str:
        """
        Génère un graphique en donut (camembert avec trou)
        
        Args:
            values: Liste des valeurs
            labels: Liste des étiquettes
            title: Titre
            size: Taille
            hole_size: Taille du trou (0-1)
            
        Returns:
            str: Code SVG
        """
        pie = self.generate_pie_chart_svg(values, labels, title, size)
        # Modifier pour ajouter un trou blanc au centre
        center = size / 2
        hole_radius = size * hole_size / 2
        
        donut = pie.replace('</svg>', f'''
    <!-- Trou central -->
    <circle cx="{center}" cy="{center}" r="{hole_radius}" fill="white" stroke="none" />
</svg>''')
        
        return donut
    
    def generate_gauge_svg(self,
                          value: float,
                          min_val: float = 0,
                          max_val: float = 100,
                          title: str = "",
                          size: int = 300,
                          thresholds: Optional[List[Dict]] = None) -> str:
        """
        Génère un indicateur de type jauge
        
        Args:
            value: Valeur à afficher
            min_val: Valeur minimale
            max_val: Valeur maximale
            title: Titre
            size: Taille
            thresholds: Seuils de couleur
            
        Returns:
            str: Code SVG
        """
        if not thresholds:
            thresholds = [
                {"value": 33, "color": "#2ecc71", "label": "Bas"},
                {"value": 66, "color": "#f39c12", "label": "Moyen"},
                {"value": 100, "color": "#e74c3c", "label": "Haut"}
            ]
        
        center_x = size / 2
        center_y = size / 2
        radius = size * 0.4
        
        # Normaliser la valeur
        normalized = (value - min_val) / (max_val - min_val) * 100
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{center_x}" y="30" font-family="Arial" font-size="14" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
'''
        
        # Dessiner l'arc de fond
        for i, threshold in enumerate(thresholds):
            start_angle = -90
            end_angle = start_angle + (threshold['value'] / 100) * 180
            
            start_rad = math.radians(start_angle)
            end_rad = math.radians(end_angle)
            
            x1 = center_x + radius * math.cos(start_rad)
            y1 = center_y + radius * math.sin(start_rad)
            x2 = center_x + radius * math.cos(end_rad)
            y2 = center_y + radius * math.sin(end_rad)
            
            svg += f'''
    <path d="M {center_x} {center_y} L {x1} {y1} A {radius} {radius} 0 0 1 {x2} {y2} Z" 
          fill="{threshold['color']}" opacity="0.3" />
'''
        
        # Dessiner l'aiguille
        angle = -90 + (normalized / 100) * 180
        rad = math.radians(angle)
        
        needle_x = center_x + radius * 0.8 * math.cos(rad)
        needle_y = center_y + radius * 0.8 * math.sin(rad)
        
        svg += f'''
    <!-- Aiguille -->
    <line x1="{center_x}" y1="{center_y}" x2="{needle_x}" y2="{needle_y}" 
          stroke="#333" stroke-width="3" />
    <circle cx="{center_x}" cy="{center_y}" r="10" fill="#333" />
    
    <!-- Valeur -->
    <text x="{center_x}" y="{center_y + 60}" font-family="Arial" font-size="24" 
          font-weight="bold" text-anchor="middle" fill="#333">
        {value:.1f}
    </text>
    
    <!-- Min/Max -->
    <text x="{center_x - radius - 20}" y="{center_y}" font-family="Arial" 
          font-size="12" text-anchor="end" fill="#666">
        {min_val}
    </text>
    <text x="{center_x + radius + 20}" y="{center_y}" font-family="Arial" 
          font-size="12" text-anchor="start" fill="#666">
        {max_val}
    </text>
</svg>'''
        
        return svg
    
    def generate_stacked_bar_chart_svg(self,
                                       data: Dict[str, List[float]],
                                       categories: List[str],
                                       title: str = "",
                                       width: int = 600,
                                       height: int = 400) -> str:
        """
        Génère un graphique en barres empilées
        
        Args:
            data: Dictionnaire {série: [valeurs]}
            categories: Catégories (axe X)
            title: Titre
            width: Largeur
            height: Hauteur
            
        Returns:
            str: Code SVG
        """
        if not data or not categories:
            return "<!-- Pas de données -->"
        
        n_categories = len(categories)
        n_series = len(data)
        bar_width = (width - 100) / n_categories
        spacing = 5
        
        # Trouver les totaux et le max
        totals = [0] * n_categories
        for series_values in data.values():
            for i, val in enumerate(series_values):
                totals[i] += val
        
        max_total = max(totals) if totals else 1
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
    <!-- Fond -->
    <rect width="100%" height="100%" fill="white" />
    
    <!-- Titre -->
    <text x="{width/2}" y="30" font-family="Arial" font-size="16" 
          font-weight="bold" text-anchor="middle" fill="#2c3e50">
        {title}
    </text>
    
    <!-- Axes -->
    <line x1="50" y1="{height-50}" x2="{width-50}" y2="{height-50}" 
          stroke="#333" stroke-width="2" />
    <line x1="50" y1="{height-50}" x2="50" y2="50" 
          stroke="#333" stroke-width="2" />
'''
        
        colors = self.colors["gradient"]
        
        # Dessiner les barres empilées
        for cat_idx in range(n_categories):
            x = 50 + cat_idx * (bar_width + spacing)
            y_start = height - 50
            
            for series_idx, (series_name, values) in enumerate(data.items()):
                if cat_idx < len(values):
                    value = values[cat_idx]
                    bar_height = (value / max_total) * (height - 150)
                    y_end = y_start - bar_height
                    
                    color = colors[series_idx % len(colors)]
                    
                    svg += f'''
    <!-- Barre {series_name} - {categories[cat_idx]} -->
    <rect x="{x}" y="{y_end}" width="{bar_width}" height="{bar_height}" 
          fill="{color}" opacity="0.8">
        <title>{series_name}: {value}</title>
    </rect>
'''
                    
                    y_start = y_end
            
            # Étiquette de catégorie
            svg += f'''
    <text x="{x + bar_width/2}" y="{height-30}" font-family="Arial" 
          font-size="10" text-anchor="middle" fill="#666">
        {categories[cat_idx]}
    </text>
'''
        
        # Légende
        legend_y = 50
        for idx, series_name in enumerate(data.keys()):
            color = colors[idx % len(colors)]
            svg += f'''
    <rect x="{width-150}" y="{legend_y + idx*25}" width="15" height="15" fill="{color}" />
    <text x="{width-130}" y="{legend_y + idx*25 + 12}" font-family="Arial" 
          font-size="12" fill="#333">
        {series_name}
    </text>
'''
        
        svg += '</svg>'
        return svg
    
    def save_chart(self, chart_svg: str, filename: str) -> str:
        """
        Sauvegarde un graphique dans un fichier
        
        Args:
            chart_svg: Code SVG du graphique
            filename: Nom du fichier
            
        Returns:
            str: Chemin complet du fichier
        """
        if not filename.endswith('.svg'):
            filename += '.svg'
        
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(chart_svg)
        
        print_success(f"Graphique sauvegardé: {filepath}")
        return filepath
    
    def get_chart_base64(self, chart_svg: str) -> str:
        """
        Convertit un graphique SVG en base64 pour inclusion HTML
        
        Args:
            chart_svg: Code SVG
            
        Returns:
            str: Données base64
        """
        import base64
        return base64.b64encode(chart_svg.encode()).decode()
    
    def get_chart_html(self, chart_svg: str, width: int = 600, height: int = 400) -> str:
        """
        Génère le code HTML pour afficher un graphique
        
        Args:
            chart_svg: Code SVG
            width: Largeur
            height: Hauteur
            
        Returns:
            str: Code HTML
        """
        return f'''<div style="width: {width}px; height: {height}px; margin: 20px auto;">
    {chart_svg}
</div>'''


# Point d'entrée pour test
if __name__ == "__main__":
    chart = ChartGenerator()
    
    # Test bar chart
    values = [25, 40, 15, 30, 20]
    labels = ['A', 'B', 'C', 'D', 'E']
    bar = chart.generate_bar_chart_svg(values, labels, "Test Bar Chart")
    chart.save_chart(bar, "test_bar.svg")
    
    # Test pie chart
    pie = chart.generate_pie_chart_svg(values, labels, "Test Pie Chart")
    chart.save_chart(pie, "test_pie.svg")
    
    # Test line chart
    series = {
        "Série 1": [10, 25, 15, 30, 20],
        "Série 2": [5, 15, 25, 20, 30]
    }
    line = chart.generate_line_chart_svg(series, labels, "Test Line Chart")
    chart.save_chart(line, "test_line.svg")
    
    print_info("Graphiques de test générés dans le dossier output")