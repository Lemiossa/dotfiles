#!/bin/sh
# Instala apenas os arquivos dos dotfiles e compila os programas suckless.
# A instalação das dependências do sistema é responsabilidade do usuário.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HOME_DIR=${HOME:?Variável HOME não está definida}

LOCAL_PREFIX=0
DRY_RUN=0

usage() {
	cat <<EOF
Uso: ./install.sh [opções]

Copia os dotfiles para \$HOME e compila dwm, dmenu, st e slstatus.
Não instala dependências do sistema (veja a seção Requisitos do README).

Opções:
  --local       Instalar os programas em \$HOME/.local (sem sudo)
  --dry-run     Mostrar os comandos sem executá-los
  -h, --help    Mostrar esta ajuda
EOF
}

while [ "$#" -gt 0 ]; do
	case "$1" in
		--local)   LOCAL_PREFIX=1 ;;
		--dry-run) DRY_RUN=1 ;;
		-h|--help) usage; exit 0 ;;
		*) printf 'Opção desconhecida: %s\n\n' "$1" >&2; usage >&2; exit 1 ;;
	esac
	shift
done

run() {
	if [ "$DRY_RUN" -eq 1 ]; then
		printf '[dry-run]'
		printf ' %s' "$@"
		printf '\n'
	else
		"$@"
	fi
}

if [ "$(id -u)" -eq 0 ]; then
	as_root() { run "$@"; }
elif command -v sudo >/dev/null 2>&1; then
	as_root() { run sudo "$@"; }
elif command -v doas >/dev/null 2>&1; then
	as_root() { run doas "$@"; }
elif [ "$LOCAL_PREFIX" -eq 1 ] || [ "$DRY_RUN" -eq 1 ]; then
	as_root() { printf 'Aviso: sem privilégio de root, pulando: %s\n' "$*" >&2; }
else
	printf 'Erro: é necessário sudo ou doas para instalar em /usr/local.\n' >&2
	printf 'Use --local para instalar em %s/.local sem privilégios.\n' >&2
	exit 1
fi

backup_if_exists() {
	file=$1
	if [ -e "$file" ] && [ "$DRY_RUN" -eq 0 ] && ! cmp -s "$file" "$ROOT/home/${file#"$HOME_DIR"/}"; then
		run cp -a "$file" "$file.bak"
		printf 'Aviso: %s já existia e foi salvo em %s.bak\n' "$file" "$file"
	fi
}

printf '==> Copiando dotfiles para %s...\n' "$HOME_DIR"
backup_if_exists "$HOME_DIR/.vimrc"
backup_if_exists "$HOME_DIR/.xinitrc"
backup_if_exists "$HOME_DIR/.local/share/dwm/autostart.sh"
run cp -a "$ROOT/home/." "$HOME_DIR"/
run chmod +x "$HOME_DIR/.xinitrc" "$HOME_DIR/.local/share/dwm/autostart.sh"

printf '==> Atualizando cache de fontes...\n'
if command -v fc-cache >/dev/null 2>&1; then
	run fc-cache -f "$HOME_DIR/.local/share/fonts"
else
	printf 'Aviso: fc-cache não encontrado; rode fc-cache -f depois de instalar fontconfig.\n' >&2
fi

printf '==> Compilando programas suckless...\n'
for prog in dwm dmenu st slstatus; do
	printf '  -> %s\n' "$prog"
	if [ "$LOCAL_PREFIX" -eq 1 ]; then
		run make -C "$HOME_DIR/suckless/$prog" clean install "PREFIX=$HOME_DIR/.local"
	else
		as_root make -C "$HOME_DIR/suckless/$prog" clean install
	fi
done

if [ "$LOCAL_PREFIX" -eq 1 ]; then
	case ":$PATH:" in
		*":$HOME_DIR/.local/bin:"*) ;;
		*) printf 'Aviso: adicione %s/.local/bin ao PATH antes de rodar startx.\n' "$HOME_DIR" >&2 ;;
	esac
fi

if [ "$DRY_RUN" -eq 1 ]; then
	printf '\nDry-run concluído: nenhuma alteração foi feita.\n'
else
	printf '\nInstalação concluída! Rode startx para iniciar o dwm.\n'
fi
