#!/bin/sh
. "$(dirname "$0")/../colors.conf"
chip="^b${COLOR_PURPLE}^^c${COLOR_DARK}^"

printf '%s 󰥔 %s ' "$chip" "$(date '+%H:%M')"
