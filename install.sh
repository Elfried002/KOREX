#!/bin/bash
# KoreX - Script d'installation principal
# Version 2.0 avec support des nouvelles intégrations
# Pour Kali Linux et Parrot Security OS uniquement

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

# Bannière
echo -e "${BLUE}"
echo '██╗  ██╗ ██████╗ ██████╗ ███████╗██╗  ██╗'
echo '██║ ██╔╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝'
echo '█████╔╝ ██║   ██║██████╔╝█████╗   ╚███╔╝ '
echo '██╔═██╗ ██║   ██║██╔══██╗██╔══╝   ██╔██╗ '
echo '██║  ██╗╚██████╔╝██║  ██║███████╗██╔╝ ██╗'
echo '╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝'
echo -e "${NC}"
echo -e "${CYAN}Advanced Security Operations Framework - Installation v2.0${NC}"
echo -e "${YELLOW}⚠️  Conçu pour Kali Linux et Parrot Security OS uniquement${NC}\n"

# Vérifier si on est en root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}[✗] Ce script doit être exécuté en root (sudo)${NC}" 
   exit 1
fi

# Vérifier que le système est Kali ou Parrot
if [[ -f /etc/os-release ]]; then
    . /etc/os-release
    if [[ "$ID" != "kali" && "$ID" != "parrot" ]]; then
        echo -e "${RED}[✗] KoreX est conçu uniquement pour Kali Linux et Parrot Security OS${NC}"
        echo -e "${YELLOW}[!] Système détecté: $PRETTY_NAME${NC}"
        echo -e "${YELLOW}[!] L'installation peut échouer sur d'autres distributions${NC}"
        read -p "Continuer quand même? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        echo -e "${GREEN}[✓] Système compatible: $PRETTY_NAME${NC}\n"
    fi
fi

# ===== INSTALLATION FIXE =====
INSTALL_PATH="/usr/share/korex"
TOOLS_PATH="/opt/korex-tools"
echo -e "${GREEN}[+] Installation dans: ${INSTALL_PATH} (fixe)${NC}"
echo -e "${GREEN}[+] Outils dans: ${TOOLS_PATH} (fixe)${NC}"

# ===== DEMANDER LE CHEMIN DES DONNÉES =====
echo -e "\n${YELLOW}[?] Où voulez-vous stocker les données générées (payloads, rapports, loot) ?${NC}"
echo -e "    Par défaut: ${CYAN}/home/$SUDO_USER/korex_data${NC}"
read -p "    Chemin: " DATA_PATH
if [ -z "$DATA_PATH" ]; then
    DATA_PATH="/home/$SUDO_USER/korex_data"
fi
DATA_PATH=$(echo "$DATA_PATH" | sed 's:/*$::')

echo -e "\n${GREEN}[+] Données dans: ${DATA_PATH}${NC}\n"

# Créer les répertoires
mkdir -p "$INSTALL_PATH"
mkdir -p "$TOOLS_PATH"
mkdir -p "$DATA_PATH"/{payloads/{traditional,modern_c2,fileless},reports,loot,temp,keys,charts}
mkdir -p "$DATA_PATH"/logs

echo -e "${BLUE}[+] Début de l'installation de KoreX v2.0...${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 1: Mise à jour du système
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[1/8] Mise à jour du système...${NC}"
apt update -qq
echo -e "${GREEN}[✓] Système mis à jour${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 2: Installation des dépendances système de base
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[2/8] Installation des dépendances système de base...${NC}"

SYSTEM_DEPS=(
    "python3"
    "python3-pip"
    "python3-venv"
    "python3-full"
    "python3-dev"
    "build-essential"
    "nmap"
    "metasploit-framework"
    "masscan"
    "hydra"
    "medusa"
    "upx"
    "curl"
    "wget"
    "git"
    "jq"
    "libssl-dev"
    "libffi-dev"
    "mono-complete"
    "net-tools"
    "socat"
)

for dep in "${SYSTEM_DEPS[@]}"; do
    echo -e "  ${BLUE}→ Installation de $dep...${NC}"
    apt install -y -qq "$dep" > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        echo -e "    ${GREEN}[✓] $dep installé${NC}"
    else
        echo -e "    ${RED}[✗] Échec installation $dep${NC}"
    fi
done
echo -e "${GREEN}[✓] Dépendances système installées${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 3: Installation des outils optionnels
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[3/8] Installation des outils optionnels...${NC}"

# Installation de rustscan via cargo si nécessaire
if ! command -v rustscan &> /dev/null; then
    echo -e "  ${BLUE}→ Installation de rustscan via cargo...${NC}"
    apt install -y -qq cargo > /dev/null 2>&1
    if command -v cargo &> /dev/null; then
        cargo install rustscan > /dev/null 2>&1
        if [ -f ~/.cargo/bin/rustscan ]; then
            cp ~/.cargo/bin/rustscan /usr/local/bin/ 2>/dev/null
            echo -e "    ${GREEN}[✓] rustscan installé${NC}"
        else
            echo -e "    ${YELLOW}[!] Échec installation rustscan (optionnel)${NC}"
        fi
    else
        echo -e "    ${YELLOW}[!] cargo non disponible, rustscan ignoré${NC}"
    fi
fi

# Empire
echo -e "  ${BLUE}→ Installation de empire...${NC}"
if apt install -y -qq empire > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] empire installé${NC}"
elif apt install -y -qq powershell-empire > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] powershell-empire installé${NC}"
else
    echo -e "    ${YELLOW}[!] empire non disponible (optionnel)${NC}"
fi

# Veil
echo -e "  ${BLUE}→ Installation de veil...${NC}"
if apt install -y -qq veil > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] veil installé${NC}"
else
    echo -e "    ${YELLOW}[!] veil non disponible (optionnel)${NC}"
fi

# Shellter
echo -e "  ${BLUE}→ Installation de shellter...${NC}"
if apt install -y -qq shellter > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] shellter installé${NC}"
else
    echo -e "    ${YELLOW}[!] shellter non disponible (optionnel)${NC}"
fi

# Donut
echo -e "  ${BLUE}→ Installation de donut...${NC}"
if apt install -y -qq donut > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] donut installé${NC}"
else
    echo -e "    ${YELLOW}[!] donut non disponible (optionnel)${NC}"
fi

# Sliver
echo -e "  ${BLUE}→ Installation de sliver...${NC}"
if ! command -v sliver &> /dev/null; then
    curl https://sliver.sh/install | sudo bash > /dev/null 2>&1
    if command -v sliver &> /dev/null; then
        echo -e "    ${GREEN}[✓] sliver installé${NC}"
    else
        echo -e "    ${YELLOW}[!] sliver non installé (optionnel)${NC}"
    fi
else
    echo -e "    ${GREEN}[✓] sliver déjà présent${NC}"
fi

# Neo4j (pour BloodHound)
echo -e "  ${BLUE}→ Installation de neo4j...${NC}"
if apt install -y -qq neo4j > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] neo4j installé${NC}"
else
    echo -e "    ${YELLOW}[!] neo4j non installé (optionnel)${NC}"
fi

# BloodHound
echo -e "  ${BLUE}→ Installation de bloodhound...${NC}"
if apt install -y -qq bloodhound > /dev/null 2>&1; then
    echo -e "    ${GREEN}[✓] bloodhound installé${NC}"
else
    echo -e "    ${YELLOW}[!] bloodhound non installé (optionnel)${NC}"
fi

# winPEAS et linPEAS
echo -e "\n  ${BLUE}→ Téléchargement de winPEAS...${NC}"
mkdir -p /usr/share/windows-resources/winpeas/
if wget -q https://github.com/carlospolop/PEASS-ng/releases/latest/download/winPEAS.exe -O /usr/share/windows-resources/winpeas/winPEAS.exe; then
    chmod +x /usr/share/windows-resources/winpeas/winPEAS.exe
    echo -e "    ${GREEN}[✓] winPEAS téléchargé${NC}"
else
    echo -e "    ${YELLOW}[!] Échec téléchargement winPEAS${NC}"
fi

echo -e "  ${BLUE}→ Téléchargement de linPEAS...${NC}"
mkdir -p /usr/share/peass/
if wget -q https://github.com/carlospolop/PEASS-ng/releases/latest/download/linpeas.sh -O /usr/share/peass/linpeas.sh; then
    chmod +x /usr/share/peass/linpeas.sh
    echo -e "    ${GREEN}[✓] linPEAS téléchargé${NC}"
else
    echo -e "    ${YELLOW}[!] Échec téléchargement linPEAS${NC}"
fi

echo -e "\n${GREEN}[✓] Outils optionnels installés${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 4: Installation des dépendances Python (avec virtualenv)
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[4/8] Installation des dépendances Python...${NC}"

if [ -f "requirements.txt" ]; then
    # Créer le virtual environment
    echo -e "  ${BLUE}→ Création de l'environnement virtuel Python...${NC}"
    python3 -m venv "$INSTALL_PATH/venv"
    
    # Mettre à jour pip
    echo -e "  ${BLUE}→ Mise à jour de pip...${NC}"
    "$INSTALL_PATH/venv/bin/pip" install --upgrade pip wheel setuptools > /tmp/korex_pip.log 2>&1
    
    # Installer les dépendances
    echo -e "  ${BLUE}→ Installation des paquets Python...${NC}"
    if "$INSTALL_PATH/venv/bin/pip" install -r requirements.txt > /tmp/korex_pip_install.log 2>&1; then
        echo -e "    ${GREEN}[✓] Dépendances Python installées${NC}"
    else
        echo -e "    ${RED}[✗] Échec installation dépendances Python${NC}"
        echo -e "    ${YELLOW}[!] Consultez /tmp/korex_pip_install.log pour plus de détails${NC}"
    fi
else
    echo -e "${RED}[✗] Fichier requirements.txt non trouvé${NC}\n"
    exit 1
fi
echo ""

# ----------------------------------------------------------------------------
# ÉTAPE 5: Création de l'arborescence
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[5/8] Création de l'arborescence KoreX...${NC}"

# Répertoires dans le chemin d'installation
mkdir -p "$INSTALL_PATH"/{core,modules/rats,utils,config,integrations/c2_frameworks,integrations/evasion_tools,integrations/pivoting,integrations/post_exploitation,installers,opsec,reporting/html_templates}

mkdir -p "$DATA_PATH"/{payloads/{traditional,modern_c2,fileless},reports,loot,temp,keys,charts}
mkdir -p /etc/korex
mkdir -p /home/$SUDO_USER/.korex/{logs,sessions,config}
chown -R $SUDO_USER:$SUDO_USER /home/$SUDO_USER/.korex 2>/dev/null

echo -e "  ${GREEN}[✓] Répertoires principaux créés dans $INSTALL_PATH${NC}"
echo -e "  ${GREEN}[✓] Répertoires de données créés dans $DATA_PATH${NC}"
echo -e "  ${GREEN}[✓] Répertoire des outils créé dans $TOOLS_PATH${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 6: Copie des fichiers
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[6/8] Copie des fichiers KoreX...${NC}"

# Copier core
cp -r core/* "$INSTALL_PATH/core/" 2>/dev/null
echo -e "  ${GREEN}[✓] Module core copié${NC}"

# Copier modules
cp -r modules/* "$INSTALL_PATH/modules/" 2>/dev/null
echo -e "  ${GREEN}[✓] Modules copiés (incluant RATs)${NC}"

# Copier integrations
cp -r integrations/* "$INSTALL_PATH/integrations/" 2>/dev/null
echo -e "  ${GREEN}[✓] Intégrations copiées${NC}"

# Copier installers
cp -r installers/* "$INSTALL_PATH/installers/" 2>/dev/null
echo -e "  ${GREEN}[✓] Installateurs copiés${NC}"

# Copier opsec
cp -r opsec/* "$INSTALL_PATH/opsec/" 2>/dev/null
echo -e "  ${GREEN}[✓] Modules OpSec copiés${NC}"

# Copier reporting
cp -r reporting/* "$INSTALL_PATH/reporting/" 2>/dev/null
echo -e "  ${GREEN}[✓] Modules reporting copiés${NC}"

# Copier utils
cp -r utils/* "$INSTALL_PATH/utils/" 2>/dev/null
echo -e "  ${GREEN}[✓] Utilitaires copiés${NC}"

# Copier config
cp -r config/* "$INSTALL_PATH/config/" 2>/dev/null
cp config/korex.conf /etc/korex/korex.conf 2>/dev/null

# Modifier la config avec les chemins personnalisés
sed -i "s|/usr/share/korex|$INSTALL_PATH|g" /etc/korex/korex.conf
sed -i "s|/home/user/korex_data|$DATA_PATH|g" /etc/korex/korex.conf
sed -i "s|/usr/share/korex/payloads|$DATA_PATH/payloads|g" /etc/korex/korex.conf
sed -i "s|/usr/share/korex/reports|$DATA_PATH/reports|g" /etc/korex/korex.conf
sed -i "s|/usr/share/korex/loot|$DATA_PATH/loot|g" /etc/korex/korex.conf
sed -i "s|/opt/korex-tools|$TOOLS_PATH|g" /etc/korex/korex.conf

# Copier la config utilisateur
cp /etc/korex/korex.conf /home/$SUDO_USER/.korex/config/config.conf 2>/dev/null
chown $SUDO_USER:$SUDO_USER /home/$SUDO_USER/.korex/config/config.conf 2>/dev/null

echo -e "  ${GREEN}[✓] Configuration copiée et adaptée${NC}"

# Copier le script principal
cp korex.py "$INSTALL_PATH/korex.py"

# Créer le wrapper
cat > /usr/local/bin/korex << EOF
#!/bin/bash
# KoreX wrapper v2.0
export KOREX_PATH="$INSTALL_PATH"
export KOREX_DATA="$DATA_PATH"
export KOREX_TOOLS="$TOOLS_PATH"
source "$INSTALL_PATH/venv/bin/activate"
python3 "$INSTALL_PATH/korex.py" "\$@"
EOF

chmod +x /usr/local/bin/korex
echo -e "  ${GREEN}[✓] Script principal installé (korex)${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 7: Installation des outils avancés (via Python)
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[7/8] Installation des outils avancés...${NC}"

# Lancer l'installateur Python
"$INSTALL_PATH/venv/bin/python3" -c "
import sys
sys.path.insert(0, '$INSTALL_PATH')
try:
    from installers.tool_installer import ToolInstaller
    print('  🚀 Installation des outils tiers...')
    installer = ToolInstaller()
    installer.install_all()
except Exception as e:
    print(f'  ⚠️  Erreur: {e}')
    print('  ⚠️  Vous pourrez installer les outils manuellement plus tard')
"

echo -e "${GREEN}[✓] Outils avancés installés${NC}\n"

# ----------------------------------------------------------------------------
# ÉTAPE 8: Vérification finale
# ----------------------------------------------------------------------------
echo -e "${YELLOW}[8/8] Vérification de l'installation...${NC}"

# Vérifier le wrapper
if [ -f "/usr/local/bin/korex" ]; then
    echo -e "  ${GREEN}[✓] KoreX installé dans /usr/local/bin/${NC}"
else
    echo -e "  ${RED}[✗] Échec installation du script principal${NC}"
fi

# Vérifier les permissions
if [ -x "/usr/local/bin/korex" ]; then
    echo -e "  ${GREEN}[✓] Permissions correctes${NC}"
else
    chmod +x /usr/local/bin/korex
    echo -e "  ${GREEN}[✓] Permissions corrigées${NC}"
fi

# Vérifier les modules RATs
if [ -f "$INSTALL_PATH/modules/rats/traditional_rat.py" ]; then
    echo -e "  ${GREEN}[✓] Modules RATs présents${NC}"
else
    echo -e "  ${RED}[✗] Modules RATs manquants${NC}"
fi

# Vérifier les intégrations
if [ -d "$INSTALL_PATH/integrations" ]; then
    echo -e "  ${GREEN}[✓] Intégrations présentes${NC}"
fi

echo ""

# ----------------------------------------------------------------------------
# FIN: Message de succès
# ----------------------------------------------------------------------------
echo -e "${PURPLE}"
echo " ═══════════════════════════════════════════════════════════"
echo "                                                            "
echo "               K O R E X   v 2 . 0   I N S T A L L É        "
echo "                                                            "
echo " ═══════════════════════════════════════════════════════════"
echo "                                                            "
echo "   📁 Installation : $INSTALL_PATH"
echo "   🔧 Outils       : $TOOLS_PATH"
echo "   📊 Données      : $DATA_PATH"
echo "   ⚙️  Config      : /etc/korex/korex.conf"
echo "   👤 Config user  : ~/.korex/config.conf"
echo "   🚀 Commande     : korex"
echo "                                                            "
echo "   📦 NOUVEAUTÉS V2.0 :"
echo "      • Intégrations C2  : Sliver, Mythic, Covenant"
echo "      • Outils d'évasion : PEzor, ScareCrow, AMSI.fail"
echo "      • Pivoting         : Chisel, Ligolo-ng"
echo "      • Post-Ex avancé   : BloodHound, Rubeus, Seatbelt"
echo "      • OpSec            : Jitter, Fronting, Encryption, Rotation"
echo "      • Rapports         : PDF professionnels, graphiques"
echo "                                                            "
echo "   📚 Documentation:"
echo "     • Mode interactif : sudo korex"
echo "     • Mode commande   : korex help"
echo "     • Aide module     : korex help sliver"
echo "     • Vérification    : korex --check-deps"
echo "                                                            "
echo " ═══════════════════════════════════════════════════════════"
echo -e "${NC}"

# Vérification rapide
echo -e "\n${CYAN}[+] Vérification rapide:${NC}"
if sudo -u $SUDO_USER "$INSTALL_PATH/venv/bin/python3" -c "
import sys
sys.path.insert(0, '$INSTALL_PATH')
try:
    from utils.deps import DependencyChecker
    checker = DependencyChecker()
    checker.check_all()
    checker.display_report()
except Exception as e:
    print(f'[!] Erreur: {e}')
" 2>/tmp/korex_check.log; then
    echo -e "${GREEN}[✓] Vérification OK${NC}"
else
    echo -e "${YELLOW}[!] Lancez 'korex --check-deps' pour une vérification complète${NC}"
fi

echo -e "\n${GREEN}[+] Installation terminée avec succès!${NC}"
echo -e "${YELLOW}[!] Pensez à lancer 'korex' avec sudo pour toutes les fonctionnalités${NC}\n"

exit 0