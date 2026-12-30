# Dotfiles

Setup X11 minimalista com **dwm**, **dmenu**, **st**, **slstatus**, **picom**, **dunst** e **vim**, em gruvbox dark com destaque em roxo (`#d3869b`).

Tudo é ligado por **symlink**: você dá `git pull` no repositório e as mudanças já valem no seu `$HOME`, sem duplicar arquivos no disco.

## Estrutura

```text
.
├── dwm/                       # config.h, config.def.h, patches/ e fontes do dwm
├── dmenu/                     # fontes do dmenu (launcher)
├── st/                        # fontes do st (terminal, gruvbox dark)
├── slstatus/                  # fontes do slstatus (barra de status)
├── scripts/
│   ├── autostart.sh           # iniciado pelo dwm (patch dwm-autostart)
│   ├── brightness             # brightnessctl
│   ├── volume                 # pamixer
│   ├── screenshot             # flameshot
│   ├── wallpaper              # feh
│   ├── powermenu              # dmenu + loginctl/slock
│   └── dmenu_run_desktop      # dmenu com .desktop + executáveis do PATH
├── shell/
│   ├── bashrc                 # prompt azul/verde + PATH
│   └── vimrc                  # Vim básico (gruvbox/roxo, autoclose)
├── x11/
│   ├── xinitrc                # xrdb + slstatus + dbus-run-session dwm
│   └── Xresources             # cores gruvbox, fonte e cursor
├── picom/picom.conf           # compositor (transparência/sombras)
├── dunst/dunstrc              # notificações
├── gtk/
│   ├── settings.ini           # GTK 3
│   └── .gtkrc-2.0             # GTK 2
├── fonts/JetBrainsMono/       # JetBrains Mono Nerd Font (texto)
├── fonts/SymbolsNerdFont/     # Symbols Nerd Font (ícones maiores no dwm)
├── wallpapers/                # great-wave-of-kanagawa-gruvbox.png
└── install.sh                 # cria symlinks e compila suckless
```

## Programas

| Programa | Função |
| --- | --- |
| `picom` | Compositor (transparência e sombras) |
| `dmenu` | Launcher (com `.desktop` e executáveis do PATH) |
| `st` (ou `alacritty`) | Terminal |
| `dunst` | Notificações |
| `feh` | Wallpaper |
| `brightnessctl` | Brilho |
| `pamixer` | Volume (PulseAudio/PipeWire) |
| `flameshot` | Screenshots |
| `clipmenu` | Histórico de clipboard (`clipmenud`) |
| `udiskie` | Gerenciamento de dispositivos USB |
| `slstatus` | Barra de status do dwm |
| `j4-dmenu-desktop` | Opcional: launcher `.desktop` mais completo (usa `dmenu_run_desktop` se instalado) |

## O que está configurado

- [x] Tema GTK (`Gruvbox-Material-Dark` em `gtk/settings.ini` e `.gtkrc-2.0`)
- [x] Tema de ícones (`Gruvbox-Material-Dark`)
- [x] Cursor personalizado (`Adwaita`, 24px, via `Xresources`/GTK)
- [x] Fontes (JetBrains Mono Nerd Font 14px para texto em dwm, dmenu, st, dunst, GTK e Xresources; Symbols Nerd Font 16px só para os ícones da barra do dwm via `symfont`/`drw_setsymfont`)
- [x] Wallpaper (`feh` via `scripts/autostart.sh` / `scripts/wallpaper`)
- [x] Cores do terminal (gruvbox dark em `st/config.h` e `x11/Xresources`)
- [x] Transparência via compositor (`picom/picom.conf`)
- [x] Configuração do dmenu (cores roxo/gruvbox + `.desktop` via `scripts/dmenu_run_desktop`)
- [x] Configuração do slstatus (`slstatus/config.h`: ícones Nerd Font Symbols — wifi, cpu, memória e relógio — e formato curto de data)

> Os temas GTK/ícones e cursor precisam estar instalados no sistema para aparecerem; o repositório só guarda as configurações que os referenciam.

## Requisitos (instalação manual)

O `install.sh` **não usa gerenciador de pacotes** e **não instala dependências**: instale antes pelo seu gerenciador de pacotes. A lista abaixo foi mapeada a partir de cada arquivo do repositório.

### Base (sessão gráfica)

| Dependência | Usado por | Observação |
| --- | --- | --- |
| `Xorg` + `xinit` (`startx`) | sessão X11 | sobe o ambiente gráfico |
| `xrdb` (pacote `xorg-xrdb`/xorg-apps) | `x11/xinitrc` | carrega `~/.Xresources` (`xrdb -merge`) |
| `dbus-run-session` (`dbus`) | `x11/xinitrc` | inicia o dwm dentro de uma sessão D-Bus (necessário para vários apps) |
| `slstatus` | `x11/xinitrc` | barra de status (compilado por este repo) |
| `dwm` | `x11/xinitrc` | window manager (compilado por este repo) |
| `/bin/sh` (POSIX shell) | scripts, keybinds, `install.sh` | usado em todos os scripts |
| `setxkbmap` (`xorg-setxkbmap`/x11-apps) | `scripts/autostart.sh` | define o teclado ABNT2 na inicialização |

### Compilação dos suckless (`dwm`, `dmenu`, `st`, `slstatus`)

| Dependência | Usado por | Observação |
| --- | --- | --- |
| Compilador C (`cc`/`gcc`/`clang`), `make` | `install.sh`, `*/Makefile` | compila e instala (`sudo make install`) |
| `pkg-config` | `st/config.mk` | resolve flags de `fontconfig`/`freetype2` no `st` |
| `libX11` (headers + lib) | dwm, dmenu, st, slstatus | obrigatório (inclui `X11/XF86keysym.h` para teclas de mídia) |
| `libXinerama` | dwm, dmenu | multi-monitor (pode ser removido se recompilar sem `-DXINERAMA`) |
| `libXft` | dwm, dmenu, st | renderização de fontes |
| `libXrender` | dwm | transparência/alpha (patch `alpha`) |
| `fontconfig` | dwm, dmenu, st | resolução de fontes |
| `freetype2` (headers) | dwm, dmenu, st | backend de fontes |
| `libutil`/`libm`/`librt` | st | linkadas pelo `st` (normalmente na glibc) |
| `ncurses` (`tic`) | `st` (`make install`) | instala a entrada de terminfo (`tic -sx st.info`) |
| `sudo` | `install.sh` | só na etapa `make install` |
| `curl` | `install.sh` | baixa o `vim-plug` para o Vim |

### Programas usados pelos dotfiles

| Dependência | Usado por | Obrigatório? |
| --- | --- | --- |
| `st` | `dwm/config.h` (`Mod+Enter`), `scripts/dmenu_run_desktop` (`--term`) | sim (terminal padrão) |
| `dmenu` | `scripts/dmenu_run_desktop`, `scripts/powermenu`, `dmenu_path` | sim (launcher/menus) |
| `feh` | `scripts/wallpaper`, `scripts/autostart.sh` | sim (wallpaper) |
| `picom` | `scripts/autostart.sh` + `picom/picom.conf` | opcional (compositor; autostart só roda se instalado) |
| `dunst` | `scripts/autostart.sh` + `dunst/dunstrc` | opcional (notificações) |
| `brightnessctl` | `scripts/brightness` (teclas de brilho) | opcional (laptop/brilho) |
| `pamixer` | `scripts/volume` (teclas de volume) | opcional (PulseAudio/PipeWire) |
| `flameshot` | `scripts/screenshot` (`Print`) | opcional (screenshot) |
| `clipmenu` (`clipmenud`) | `scripts/autostart.sh` | opcional (histórico de clipboard) |
| `udiskie` | `scripts/autostart.sh` | opcional (montagem automática de USB) |
| `notify-send` (`libnotify`) | `scripts/brightness`, `scripts/volume` | opcional (notificação de OSD; scripts funcionam sem) |
| `slock` | `scripts/powermenu` (Bloquear) | opcional |
| `loginctl`/`systemctl` (`systemd`) | `scripts/powermenu` | opcional (suspender/reiniciar/desligar; há fallback `doas zzz/reboot/poweroff`) |
| `j4-dmenu-desktop` | `scripts/dmenu_run_desktop` | opcional (launcher `.desktop` mais completo) |
| `vim` | uso pessoal / `shell/vimrc` | opcional |
| `firefox` | regra do `dwm/config.h` (tag 5) | opcional (exemplo de regra) |

### Fontes, temas e ícones

| Dependência | Usado por | Observação |
| --- | --- | --- |
| JetBrains Mono Nerd Font | dwm, dmenu, st, dunst, GTK, Xresources | **incluída** em `fonts/JetBrainsMono/` (symlink + `fc-cache` pelo `install.sh`) |
| Symbols Nerd Font Mono | dwm (`symfont`, ícones da barra) | **incluída** em `fonts/SymbolsNerdFont/` |
| Tema GTK `Gruvbox-Material-Dark` | `gtk/settings.ini`, `gtk/.gtkrc-2.0` | precisa estar instalado no sistema |
| Tema de ícones `Gruvbox-Material-Dark` | `gtk/settings.ini`, `gtk/.gtkrc-2.0` | precisa estar instalado no sistema |
| Cursor `Adwaita` | `gtk/*`, `x11/Xresources` | normalmente já presente |

### Observações

- **Interface Wi-Fi**: o `slstatus/config.h` usa `wlp3s0` em `wifi_essid`/`wifi_perc`. Troque pelo nome da sua interface (`ip link`).
- **Sistema**: o `slstatus` desta config lê dados do Linux (`/proc`, `/sys`) para CPU/RAM/Wi-Fi.
- **Energia**: o `powermenu` tenta `loginctl` → `systemctl` → `doas` (`zzz`/`reboot`/`poweroff`); adapte se seu sistema usa outro mecanismo.
- Os temas GTK/ícones/cursor precisam estar instalados no sistema; o repositório só guarda as configurações que os referenciam.

## Instalação

Clone o repositório em algum lugar fixo (ex.: `~/Projects/dotfiles`), instale os requisitos acima e rode na raiz dele:

```sh
./install.sh
```

O script:
1. Cria symlinks de cada arquivo de configuração para `$HOME` (e `$HOME/.config`), mantendo **uma única cópia** no repositório; se já existir um arquivo no destino, ele é movido para `<arquivo>.bak`.
2. Atualiza o cache de fontes (`fc-cache`).
3. Compila e instala `dwm`, `dmenu`, `st` e `slstatus` (`sudo make install`; o `sudo` é pedido só nessa etapa). Mesmo rodando `sudo ./install.sh`, os links são criados no `$HOME` do seu usuário, nunca em `/root`.

Depois:

```sh
startx
```

Para atualizar: `git pull` no repositório (e recompile se mexeu em `config.h` de algum programa suckless).

## Autostart

O `dwm` tem o patch `dwm-autostart`, que executa `$HOME/.local/share/dwm/autostart.sh` (link para `scripts/autostart.sh`). Ele inicia:

- `scripts/wallpaper` (`feh --bg-fill`)
- `picom --config ~/.config/picom/picom.conf`
- `dunst`
- `clipmenud`
- `udiskie -t`

O `.xinitrc` carrega `.Xresources` (`xrdb -merge`), sobe `slstatus &` e executa `exec dbus-run-session dwm` (sessão D-Bus para apps que dependem dela).

## dmenu com `.desktop`

`Mod + p` chama `scripts/dmenu_run_desktop`:
- Se `j4-dmenu-desktop` estiver instalado, ele é usado (lê `~/.local/share/applications` e `/usr/share/applications`, incluindo programas do usuário).
- Caso contrário, o script monta a lista de nomes dos arquivos `.desktop` + executáveis do `PATH`, mostra no `dmenu` com as cores gruvbox/roxo e executa a escolha.

## Atalhos do dwm

`Mod` = `Alt` (`Mod1`)

| Tecla | Ação |
| --- | --- |
| `Mod + Enter` | Abre `st` |
| `Mod + p` | Launcher (`dmenu_run_desktop`) |
| `Mod + Shift + Enter` | Zoom (master / tela cheia) |
| `Mod + j` / `Mod + k` | Foca próxima / anterior janela |
| `Mod + h` / `Mod + l` | Ajusta área master |
| `Mod + i` / `Mod + d` | Mais / menos janelas no master |
| `Mod + Espaço` | Alterna flutuante |
| `Mod + Shift + Espaço` | Próximo layout |
| `Mod + b` | Mostra/oculta barra |
| `Mod + -` / `Mod + =` / `Mod + Shift + =` | Ajusta/reseta gaps |
| `Mod + 1..5` / `Mod + 0` | Troca de workspace (5 no total) / mostra todas |
| `Mod + Shift + e` | Menu de energia (`powermenu`) |
| `Print` | Screenshot (`flameshot gui`) |
| `XF86AudioRaise/LowerVolume`, `XF86AudioMute` | Volume (`pamixer`) |
| `XF86MonBrightnessUp/Down` | Brilho (`brightnessctl`) |
| `Mod + Shift + q` | Sai do dwm |

## Personalização

- **Roxo do gruvbox**: `col_purple` (`#d3869b`) em `dwm/config.h` (janela selecionada, bordas e dmenu), `dunst/dunstrc`, `picom/picom.conf`, `scripts/dmenu_run_desktop` e `x11/Xresources`. Para trocar o destaque, edite esses arquivos e recompile o `dwm`.
- **Wallpaper**: coloque o arquivo em `wallpapers/` e ajuste o caminho em `scripts/wallpaper`.
- **Tema/ícones/cursor**: `gtk/settings.ini`, `gtk/.gtkrc-2.0` e `x11/Xresources`.
