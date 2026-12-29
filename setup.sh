#!/usr/bin/env bash
set -euo pipefail

# Termux MiUnlock NG — Hardened Installer
# Supports Termux (Android + USB OTG) and Desktop (Linux / macOS).
# Zero opaque binaries (.apk/.jar), zero Java/Perl dependencies.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_TERMUX_ADB=false

usage() {
    cat <<'EOF'
Uso: ./setup.sh [OPCIONES]

Opciones:
  --install-termux-adb   En Termux, confirma explícitamente la instalación de
                         termux-adb/termux-fastboot desde el repositorio oficial
                         nohajc/termux-adb (requerido para Fastboot vía USB OTG).
  -h, --help             Muestra esta ayuda y sale.
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --install-termux-adb)
            INSTALL_TERMUX_ADB=true
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "[ERROR] Opción desconocida: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

install_termux_adb_repo() {
    echo ""
    echo "[*] Configurando repositorio oficial nohajc/termux-adb..."
    echo "    Origen: https://nohajc.github.io (https://github.com/nohajc/termux-adb-fastboot)"

    if ! command -v curl >/dev/null 2>&1; then
        pkg install -y curl
    fi

    local prefix_dir="${PREFIX:-/data/data/com.termux/files/usr}"
    local keyring_dir="${prefix_dir}/share/keyrings"
    local keyring_path="${keyring_dir}/nohajc.gpg"
    local tmp_gpg
    tmp_gpg="$(mktemp)"

    mkdir -p "${prefix_dir}/etc/apt/sources.list.d" "${keyring_dir}"

    if ! curl --proto '=https' --tlsv1.2 -fsSL "https://nohajc.github.io/nohajc.gpg" -o "${tmp_gpg}"; then
        rm -f "${tmp_gpg}"
        echo "[ERROR] No se pudo descargar la llave GPG de nohajc/termux-adb." >&2
        return 1
    fi

    if [[ ! -s "${tmp_gpg}" ]] || ! python3 -c '
import sys
data = open(sys.argv[1], "rb").read()
if not data:
    sys.exit(1)
is_armor = b"-----BEGIN PGP PUBLIC KEY BLOCK-----" in data
b0 = data[0]
is_binary_pgp = bool(b0 & 0x80) and (
    ((b0 & 0x40) and (b0 & 0x3F) == 6) or ((not (b0 & 0x40)) and ((b0 & 0x3C) >> 2) == 6)
)
sys.exit(0 if (is_armor or is_binary_pgp) else 1)
' "${tmp_gpg}"; then
        rm -f "${tmp_gpg}"
        echo "[ERROR] El archivo descargado no parece ser una llave pública OpenPGP válida." >&2
        return 1
    fi

    local key_sha256
    key_sha256="$(python3 -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "${tmp_gpg}")"
    echo "    SHA-256 de la llave descargada: ${key_sha256}"

    chmod 0644 "${tmp_gpg}"
    mv -f "${tmp_gpg}" "${keyring_path}"

    printf 'deb [signed-by=%s] https://nohajc.github.io termux extras\n' "${keyring_path}" \
        > "${prefix_dir}/etc/apt/sources.list.d/nohajc.list"

    pkg update -y
    pkg install -y termux-adb
    echo "[OK] termux-adb y termux-fastboot instalados correctamente."
}

setup_termux() {
    echo "[*] Entorno detectado: Termux (Android)"
    echo "[*] Instalando únicamente paquetes oficiales mínimos de Termux..."
    echo "    (python, python-cryptography, termux-api, android-tools)"
    echo "    Sin openjdk-17, sin perl, sin vim y sin binarios .apk/.jar."

    pkg update -y
    pkg install -y python python-cryptography termux-api android-tools

    if ! command -v termux-fastboot >/dev/null 2>&1; then
        if [[ "${INSTALL_TERMUX_ADB}" == "true" ]]; then
            install_termux_adb_repo
        elif [[ -t 0 ]]; then
            echo ""
            echo "[?] Para usar Fastboot por USB OTG sin root en Android se recomienda"
            echo "    instalar 'termux-adb' (que incluye 'termux-fastboot') desde el"
            echo "    repositorio comunitario oficial: https://github.com/nohajc/termux-adb-fastboot"
            read -r -p "¿Deseas agregar ese repositorio e instalar termux-adb ahora? [y/N]: " reply || reply="n"
            case "${reply}" in
                [yY]|[yY][eE][sS])
                    install_termux_adb_repo
                    ;;
                *)
                    echo "[*] Omitiendo termux-adb. Puedes instalarlo luego ejecutando:"
                    echo "    ./setup.sh --install-termux-adb"
                    ;;
            esac
        else
            echo "[*] Nota: 'termux-fastboot' no está instalado. Si usarás USB OTG en Termux,"
            echo "    ejecuta './setup.sh --install-termux-adb' para confirmar su instalación."
        fi
    else
        echo "[OK] termux-fastboot ya se encuentra instalado."
    fi

    echo "[*] Instalando termux-miunlock-ng en modo local editable..."
    if python3 -c "import cryptography, setuptools" >/dev/null 2>&1; then
        python3 -m pip install --no-build-isolation --no-deps -e "${SCRIPT_DIR}"
    elif python3 -c "import cryptography" >/dev/null 2>&1; then
        python3 -m pip install --no-deps -e "${SCRIPT_DIR}"
    else
        python3 -m pip install -e "${SCRIPT_DIR}"
    fi

    echo ""
    echo "[OK] Instalación en Termux completada."
    echo "     Prueba el comando: miunlock-ng --help"
}

setup_desktop() {
    local os_name
    os_name="$(uname -s)"
    echo "[*] Entorno detectado: ${os_name} (Escritorio)"

    if ! command -v python3 >/dev/null 2>&1; then
        echo "[ERROR] No se encontró 'python3'. Instala Python 3.9 o superior y vuelve a intentar." >&2
        exit 1
    fi

    if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
        echo "[ERROR] Se requiere Python >= 3.9. Versión detectada: $(python3 --version)" >&2
        exit 1
    fi
    echo "[OK] $(python3 --version) detectado."

    if command -v fastboot >/dev/null 2>&1; then
        echo "[OK] fastboot detectado en: $(command -v fastboot)"
    else
        echo "[AVISO] No se encontró 'fastboot' en el PATH."
        if [[ "${os_name}" == "Darwin" ]]; then
            echo "        Instálalo con: brew install android-platform-tools"
        else
            echo "        Instálalo con tu gestor de paquetes, por ejemplo:"
            echo "          Debian/Ubuntu: sudo apt install android-tools-fastboot"
            echo "          Arch Linux:    sudo pacman -S android-tools"
            echo "          Fedora:        sudo dnf install android-tools"
        fi
    fi

    local venv_dir="${SCRIPT_DIR}/.venv"
    if [[ ! -d "${venv_dir}" ]]; then
        echo "[*] Creando entorno virtual en ${venv_dir}..."
        python3 -m venv "${venv_dir}"
    fi

    echo "[*] Instalando termux-miunlock-ng y dependencias (cryptography)..."
    "${venv_dir}/bin/python" -m pip install --upgrade pip
    "${venv_dir}/bin/python" -m pip install -e "${SCRIPT_DIR}"

    echo ""
    echo "[OK] Instalación en escritorio completada."
    echo "     Activa el entorno virtual con:"
    echo "       source \"${venv_dir}/bin/activate\""
    echo "     Y ejecuta:"
    echo "       miunlock-ng --help"
}

if command -v termux-info >/dev/null 2>&1; then
    setup_termux
else
    setup_desktop
fi
