#!/bin/sh
. "$(dirname "$0")/../colors.conf"
chip="^b${COLOR_ORANGE}^^c${COLOR_DARK}^"

bat=/sys/class/power_supply/BAT0
if [ -r "$bat/capacity" ]; then
    cap=$(cat "$bat/capacity")
    status=$(cat "$bat/status" 2>/dev/null)
    case "$status" in
        Charging) printf '%s󰂄 %s%% ' "$chip" "$cap" ;;
        Discharging)
            if [ "$cap" -le 20 ] 2>/dev/null; then
                printf '%s󰂃 %s%% ' "$chip" "$cap"
            else
                printf '%s󰂆 %s%% ' "$chip" "$cap"
            fi
            ;;
        Full) printf '%s󰁹 %s%% ' "$chip" "$cap" ;;
        *)    printf '%s󰁹 %s%% ' "$chip" "$cap" ;;
    esac
else
    printf '%s 󰁹 N/A ' "$chip"
fi
