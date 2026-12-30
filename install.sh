#!/bin/sh
set -e

# Mesmo rodando com sudo, usa o HOME do usuário real (não /root)
USER=${SUDO_USER:-$(id -un)}
HOME_DIR=$(getent passwd "$USER" | cut -d: -f6)
REPO=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

link() {
	src=$1 dst=$2
	mkdir -p "$(dirname "$dst")"
	[ "$(readlink "$dst" 2>/dev/null || true)" = "$src" ] && return 0
	if [ -e "$dst" ] || [ -L "$dst" ]; then
		mv "$dst" "$dst.bak"
		printf 'Aviso: %s existia e foi salvo em %s.bak\n' "$dst" "$dst"
	fi
	ln -s "$src" "$dst"
}

link "$REPO/shell/bashrc"          "$HOME_DIR/.bashrc"
link "$REPO/shell/vimrc"           "$HOME_DIR/.vimrc"
link "$REPO/shell/vim/syntax"      "$HOME_DIR/.vim/syntax"
link "$REPO/shell/vim/ftdetect"    "$HOME_DIR/.vim/ftdetect"
link "$REPO/x11/xinitrc"           "$HOME_DIR/.xinitrc"
link "$REPO/x11/Xresources"        "$HOME_DIR/.Xresources"
link "$REPO/scripts/autostart.sh"  "$HOME_DIR/.local/share/dwm/autostart.sh"
link "$REPO/picom/picom.conf"      "$HOME_DIR/.config/picom/picom.conf"
link "$REPO/dunst/dunstrc"         "$HOME_DIR/.config/dunst/dunstrc"
link "$REPO/gtk/settings.ini"      "$HOME_DIR/.config/gtk-3.0/settings.ini"
link "$REPO/gtk/.gtkrc-2.0"        "$HOME_DIR/.gtkrc-2.0"
link "$REPO/fonts/JetBrainsMono"      "$HOME_DIR/.local/share/fonts/JetBrainsMono"
link "$REPO/fonts/SymbolsNerdFont"    "$HOME_DIR/.local/share/fonts/SymbolsNerdFont"
link "$REPO/wallpapers"            "$HOME_DIR/Pictures/Wallpapers"
link "$REPO/scripts"               "$HOME_DIR/suckless/scripts"

for prog in dwm dmenu st slstatus; do
	link "$REPO/$prog" "$HOME_DIR/suckless/$prog"
done

fc-cache -f "$HOME_DIR/.local/share/fonts"

for prog in dwm dmenu st slstatus; do
	(cd "$REPO/$prog" && make clean && sudo make install)
done

if [ "$(id -u)" -eq 0 ]; then
	for prog in dwm dmenu st slstatus; do
		chown -R "$USER:$USER" "$REPO/$prog"
	done
fi

curl -fLo ~/.vim/autoload/plug.vim --create-dirs \
    https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim

vim +PlugInstall +qall

printf 'Pronto. Rode startx.\n'
