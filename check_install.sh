#!/bin/bash
# KoreX - Script de vérification post-installation
# Version 2.0 avec vérification des nouvelles intégrations

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}         VÉRIFICATION COMPLÈTE DE L'INSTALLATION            ${NC}"
echo -e "${CYAN}                    KOREX v2.0                              ${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

# ============================================================================
# VÉRIFICATION DE KOREX
# ============================================================================
echo -e "${YELLOW}[1/7] Vérification de Korex...${NC}"

# Vérifier le binaire
if [ -f /usr/local/bin/korex ]; then
    echo -e "  ${GREEN}[✓] Korex installé dans /usr/local/bin/${NC}"
else
    echo -e "  ${RED}[✗] Korex non trouvé dans /usr/local/bin/${NC}"
fi

# Vérifier le répertoire d'installation
if [ -d /usr/share/korex ]; then
    echo -e "  ${GREEN}[✓] Répertoire d'installation: /usr/share/korex${NC}"
    
    # Vérifier les sous-répertoires
    for dir in core modules utils config integrations installers opsec reporting; do
        if [ -d "/usr/share/korex/$dir" ]; then
            echo -e "    ${GREEN}[✓] $dir/${NC}"
        else
            echo -e "    ${RED}[✗] $dir/ manquant${NC}"
        fi
    done
else
    echo -e "  ${RED}[✗] Répertoire d'installation non trouvé${NC}"
fi

# ============================================================================
# VÉRIFICATION DES OUTILS DE BASE
# ============================================================================
echo -e "\n${YELLOW}[2/7] Vérification des outils de base...${NC}"

TOOLS_BASE=(
    "python3"
    "pip3"
    "nmap"
    "msfvenom"
    "msfconsole"
    "curl"
    "wget"
    "git"
    "hydra"
    "medusa"
)

for tool in "${TOOLS_BASE[@]}"; do
    if command -v $tool &> /dev/null; then
        echo -e "  ${GREEN}[✓] $tool${NC}"
    else
        echo -e "  ${RED}[✗] $tool${NC}"
    fi
done

# ============================================================================
# VÉRIFICATION DES OUTILS OPTIONNELS
# ============================================================================
echo -e "\n${YELLOW}[3/7] Vérification des outils optionnels...${NC}"

OPTIONAL_TOOLS=(
    "rustscan"
    "masscan"
    "empire"
    "upx"
    "donut"
    "veil"
    "shellter"
    "mcs"
    "sliver"
    "neo4j"
    "bloodhound"
)

for tool in "${OPTIONAL_TOOLS[@]}"; do
    if command -v $tool &> /dev/null; then
        echo -e "  ${GREEN}[✓] $tool${NC}"
    else
        echo -e "  ${YELLOW}[!] $tool (optionnel)${NC}"
    fi
done

# ============================================================================
# VÉRIFICATION DES OUTILS PERSONNALISÉS (/opt/korex-tools)
# ============================================================================
echo -e "\n${YELLOW}[4/7] Vérification des outils personnalisés...${NC}"

if [ -d "/opt/korex-tools" ]; then
    echo -e "  ${GREEN}[✓] Répertoire /opt/korex-tools trouvé${NC}"
    
    CUSTOM_TOOLS=(
        "PEzor"
        "ScareCrow"
        "ligolo-ng"
        "SharpHound"
        "Rubeus"
        "Seatbelt"
        "Mythic"
        "Covenant"
    )
    
    for tool in "${CUSTOM_TOOLS[@]}"; do
        if [ -d "/opt/korex-tools/$tool" ] || [ -f "/opt/korex-tools/$tool/$tool.exe" ] || [ -f "/opt/korex-tools/$tool/$tool" ]; then
            echo -e "    ${GREEN}[✓] $tool${NC}"
        else
            echo -e "    ${YELLOW}[!] $tool (non installé)${NC}"
        fi
    done
else
    echo -e "  ${YELLOW}[!] Répertoire /opt/korex-tools non trouvé${NC}"
fi

# ============================================================================
# VÉRIFICATION DES CHEMINS DE DONNÉES
#============================================================================
echo -e "\n${YELLOW}[5/7] Vérification des chemins de données...${NC}"

# Chercher le répertoire de données
if [ -f /etc/korex/korex.conf ]; then
    DATA_DIR=$(grep -E "^DATA_DIR" /etc/korex/korex.conf | cut -d'=' -f2 | tr -d ' ')
    if [ -z "$DATA_DIR" ]; then
        DATA_DIR="/home/$(whoami)/korex_data"
    fi
else
    DATA_DIR="/home/$(whoami)/korex_data"
fi

if [ -d "$DATA_DIR" ]; then
    echo -e "  ${GREEN}[✓] Répertoire de données: $DATA_DIR${NC}"
    
    # Vérifier les sous-répertoires
    for subdir in payloads reports loot temp keys charts; do
        if [ -d "$DATA_DIR/$subdir" ]; then
            echo -e "    ${GREEN}[✓] $subdir/${NC}"
        else
            echo -e "    ${YELLOW}[!] $subdir/ manquant${NC}"
        fi
    done
else
    echo -e "  ${YELLOW}[!] Répertoire de données non trouvé: $DATA_DIR${NC}"
fi

# ============================================================================
# VÉRIFICATION DES DÉPENDANCES PYTHON
# ============================================================================
echo -e "\n${YELLOW}[6/7] Vérification des dépendances Python...${NC}"

if [ -d "/usr/share/korex/venv" ]; then
    echo -e "  ${GREEN}[✓] Environnement virtuel trouvé${NC}"
    
    # Liste des paquets importants
    PYTHON_PACKAGES=(
        "colorama"
        "requests"
        "jinja2"
        "pyyaml"
        "tabulate"
        "paramiko"
        "cryptography"
    )
    
    for pkg in "${PYTHON_PACKAGES[@]}"; do
        if /usr/share/korex/venv/bin/pip show $pkg &> /dev/null; then
            echo -e "    ${GREEN}[✓] $pkg${NC}"
        else
            echo -e "    ${RED}[✗] $pkg${NC}"
        fi
    done
else
    echo -e "  ${YELLOW}[!] Environnement virtuel non trouvé${NC}"
fi

# ============================================================================
# VÉRIFICATION FINALE
# ============================================================================
echo -e "\n${YELLOW}[7/7] Test rapide de Korex...${NC}"

if command -v korex &> /dev/null; then
    VERSION=$(korex --version 2>/dev/null | head -1)
    echo -e "  ${GREEN}[✓] Korex répond: ${VERSION:-version inconnue}${NC}"
    
    # Test des chemins
    PATHS=$(korex --paths 2>/dev/null)
    if [ $? -eq 0 ]; then
        echo -e "  ${GREEN}[✓] Commande --paths fonctionne${NC}"
    else
        echo -e "  ${YELLOW}[!] Commande --paths échouée${NC}"
    fi
else
    echo -e "  ${RED}[✗] Korex ne répond pas${NC}"
fi

# ============================================================================
# RÉSUMÉ
# ============================================================================
echo -e "\n${PURPLE}═══════════════════════════════════════════════════════════${NC}"
echo -e "${PURPLE}                     RÉSUMÉ                                  ${NC}"
echo -e "${PURPLE}═══════════════════════════════════════════════════════════${NC}"

echo -e "\n${GREEN}✅ Korex v2.0 est installé avec les composants suivants:${NC}"
echo -e "  • Interface interactive et mode commande"
echo -e "  • Modules de base (recon, payload, c2, exploit, postex)"
echo -e "  • Générateurs RATs (traditionnels, modernes, fileless)"
echo -e "  • Intégrations C2 (Sliver, Mythic, Covenant)"
echo -e "  • Outils d'évasion (PEzor, ScareCrow, AMSI.fail)"
echo -e "  • Outils de pivoting (Chisel, Ligolo-ng)"
echo -e "  • Post-exploitation avancée (BloodHound, Rubeus, Seatbelt)"
echo -e "  • Modules OpSec (jitter, fronting, encryption, rotation)"

echo -e "\n${YELLOW}⚠️  Remarques:${NC}"
echo -e "  • Certains outils optionnels peuvent nécessiter une installation manuelle"
echo -e "  • Utilisez 'korex --check-deps' pour une vérification détaillée"
echo -e "  • Les rapports PDF nécessitent weasyprint (pip install weasyprint)"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}              VÉRIFICATION TERMINÉE                           ${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

exit 0