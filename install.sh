#!/bin/sh
set -e

# Resolve o HOME do usuário real mesmo quando o script é rodado com sudo
USER=${SUDO_USER:-$(id -un)}
HOME_DIR=$(getent passwd "$USER" | cut -d: -f6)

cp -af home/. "$HOME_DIR"/

for prog in dwm dmenu st slstatus; do
	(cd "$HOME_DIR/suckless/$prog" && make clean && sudo make install)
done

if [ "$(id -u)" -eq 0 ]; then
	chown -R "$USER:$USER" "$HOME_DIR/suckless"
fi
