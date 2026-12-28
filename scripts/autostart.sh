#!/bin/sh
# Executado pelo dwm na inicialização (patch dwm-autostart).
# Garante que scripts/ esteja no PATH para os atalhos do dwm.
export PATH="$HOME/.local/bin:$HOME/suckless/scripts:$PATH"

# Teclado ABNT2
setxkbmap br &

# Wallpaper
"$HOME/suckless/scripts/wallpaper" &

# Compositor (transparência/sombras)
command -v picom >/dev/null 2>&1 && picom --config "$HOME/.config/picom/picom.conf" &

# Notificações
command -v dunst >/dev/null 2>&1 && dunst &

# Clipboard (histórico via clipmenu; requer clipmenud)
command -v clipmenud >/dev/null 2>&1 && clipmenud &

# Montagem automática de USB
command -v udiskie >/dev/null 2>&1 && udiskie -t &
