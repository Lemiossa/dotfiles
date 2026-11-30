#!/bin/bash

[[ $- != *i* ]] && return

alias cp='cp -iv'
alias mv='mv -iv'
alias rm='rm -iv'
alias mkdir='mkdir -pv'
alias grep='grep --color=auto'
alias ls='ls --color=auto'
alias fmtcpp='if command -v clang-format >/dev/null; then find . -type f \( -name "*.c" -o -name "*.h" -o -name "*.cpp" -o -name "*.hpp" \) -print0 | xargs -0 clang-format -i --style="{BasedOnStyle: LLVM, UseTab: Always, TabWidth: 4, IndentWidth: 4}"; else echo "Error: clang-format not found"; fi'

# Prompt e ls na paleta Nord (truecolor no prompt; LS_COLORS não aceita hex).
export PS1='\[\e[38;2;180;142;173m\]\w \[\e[38;2;136;192;208m\]$ \[\e[0m\]'
export LS_COLORS='rs=0:di=38;5;67:ln=38;5;110:pi=38;5;109:so=38;5;139:bd=38;5;240:cd=38;5;240:or=01;38;5;131:mi=01;38;5;131:ex=38;5;144:fi=38;5;254:'

if [ -d "$HOME/.local/bin" ]; then
	export PATH="$HOME/.local/bin:$PATH"
fi
