#!/bin/sh
. "$(dirname "$0")/../colors.conf"
chip="^b${COLOR_YELLOW}^^c${COLOR_DARK}^"

# Clique esquerdo no bloco de volume abre o pavucontrol ($BUTTON=1).
case $BUTTON in
    1) setsid pavucontrol & ;;
esac

if command -v pactl >/dev/null 2>&1; then
    vol=$(pactl get-sink-volume @DEFAULT_SINK@ 2>/dev/null | awk '/Volume:/ { gsub(/%/, "", $5); print $5; exit }')
    mute=$(pactl get-sink-mute @DEFAULT_SINK@ 2>/dev/null | awk '{ print $2; exit }')
    if [ "$mute" = "yes" ]; then
        printf '%s 󰖁 muted ' "$chip"
    elif [ -n "$vol" ]; then
        printf '%s 󰕾 %s%% ' "$chip" "$vol"
    else
        printf '%s 󰖀 ? ' "$chip"
    fi
else
    printf '%s 󰖀 ? ' "$chip"
fi
