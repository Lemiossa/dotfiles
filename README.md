# Dotfiles

Meus dotfiles para um setup X11 minimalista: **dwm**, **dmenu**, **st**, **slstatus** e **vim**, com paleta **gruvbox dark** e destaque em **roxo** (`#d3869b`, gruvbox *bright purple*).

## Estrutura

```text
home/
├── .vimrc                              # Vim básico (gruvbox + roxo, autoclose, indentação)
├── .xinitrc                            # Inicia slstatus e dwm via startx
├── .local/
│   ├── share/dwm/autostart.sh          # Autostart do dwm (feh + wallpaper)
│   └── share/fonts/Terminess/          # Terminess Nerd Font
├── Pictures/Wallpapers/                # Wallpaper padrão
└── suckless/
    ├── dwm/                            # patches: autostart, alpha, fullgaps
    ├── dmenu/
    ├── st/                             # patch: gruvbox dark
    └── slstatus/
```

## Requisitos

- **Xorg** com `startx` (`xorg`, `xorg-xinit` no Arch; `xserver-xorg`, `xinit` no Debian/Ubuntu)
- **Compilador C** e `make` (`base-devel` no Arch; `build-essential` no Debian/Ubuntu)
- **Headers de X11, Xinerama, Xft, Xrender, fontconfig e FreeType**, além de `pkg-config` (usado pelo `st`):
  - Arch: `sudo pacman -S libx11 libxinerama libxft libxrender fontconfig freetype2 pkgconf`
  - Debian/Ubuntu: `sudo apt install libx11-dev libxinerama-dev libxft-dev libxrender-dev libfontconfig1-dev libfreetype6-dev pkg-config`
- **feh** (define o wallpaper) e **vim**
  - Arch: `sudo pacman -S feh vim`
  - Debian/Ubuntu: `sudo apt install feh vim`
- Permissão para instalar em `/usr/local` (padrão nos `config.mk`), ou usar `PREFIX="$HOME/.local"` e garantir que `$HOME/.local/bin` esteja no `PATH`.

## Instalação

### Forma rápida (script)

Dentro da raiz do repositório:

```sh
./install.sh
```

**Antes de rodar, instale as dependências manualmente** (veja [Requisitos](#requisitos)): o script não usa gerenciador de pacotes e apenas instala os arquivos.

Ele faz backup de `.vimrc`, `.xinitrc` e `autostart.sh` caso já existam, copia `home/` para `$HOME`, atualiza o cache de fontes e compila `dwm`, `dmenu`, `st` e `slstatus`.

Opções:

| Opção | Efeito |
| --- | --- |
| `--local` | Instala os programas em `$HOME/.local` sem `sudo` (adicione `$HOME/.local/bin` ao `PATH`) |
| `--dry-run` | Mostra os comandos que seriam executados, sem alterar nada |
| `-h`, `--help` | Mostra a ajuda |

Exemplo para testar antes de instalar: `./install.sh --dry-run`.

### Passo a passo manual

1. Baixe/clone este repositório e entre na pasta dele:

   ```sh
   git clone <url-do-repo> ~/Projects/dotfiles
   cd ~/Projects/dotfiles
   ```

2. Copie o conteúdo de `home/` para o seu `$HOME` (isso inclui `.vimrc`, `.xinitrc`, fontes, wallpaper, `autostart.sh` e os fontes em `~/suckless`):

   ```sh
   cp -a home/. "$HOME"/
   ```

   Se preferir não copiar os fontes dos programas, use links simbólicos apenas para os arquivos de configuração:

   ```sh
   ln -sf "$PWD/home/.vimrc" "$HOME/.vimrc"
   ln -sf "$PWD/home/.xinitrc" "$HOME/.xinitrc"
   mkdir -p "$HOME/.local/share/dwm"
   ln -sf "$PWD/home/.local/share/dwm/autostart.sh" "$HOME/.local/share/dwm/autostart.sh"
   ln -s "$PWD/home/.local/share/fonts/Terminess" "$HOME/.local/share/fonts/Terminess"
   ln -s "$PWD/home/Pictures/Wallpapers" "$HOME/Pictures/Wallpapers"
   ln -s "$PWD/home/suckless" "$HOME/suckless"
   ```

3. Atualize o cache de fontes para o `dwm`, `dmenu` e `st` encontrarem a Terminess Nerd Font:

   ```sh
   fc-cache -f "$HOME/.local/share/fonts"
   ```

4. Compile e instale os programas suckless:

   ```sh
   for prog in dwm dmenu st slstatus; do
     (cd "$HOME/suckless/$prog" && sudo make clean install)
   done
   ```

   Sem `sudo`, instale no seu usuário (e tenha `$HOME/.local/bin` no `PATH`):

   ```sh
   for prog in dwm dmenu st slstatus; do
     (cd "$HOME/suckless/$prog" && make clean install PREFIX="$HOME/.local")
   done
   ```

5. Inicie a sessão gráfica:

   ```sh
   startx
   ```

   O `.xinitrc` já sobe o `slstatus &` e executa `exec dwm`.

## Autostart e wallpaper

O `dwm` foi compilado com o patch `dwm-autostart`, que procura `autostart.sh` (e opcionalmente `autostart_blocking.sh`) nestas pastas, nesta ordem:

1. `$XDG_DATA_HOME/dwm`
2. `$HOME/.local/share/dwm`
3. `$HOME/.dwm`

O script `~/.local/share/dwm/autostart.sh` executado na inicialização define o wallpaper com `feh`:

```sh
feh --bg-fill "$HOME/Pictures/Wallpapers/great-wave-of-kanagawa-gruvbox.png"
```

Para trocar o wallpaper, substitua o arquivo em `~/Pictures/Wallpapers/` ou edite o caminho no script. O `feh` também grava `~/.fehbg`, que pode ser executado para reaplicar o fundo. Lembre-se de manter o `autostart.sh` com permissão de execução (`chmod +x`).

## Tema e personalização

- **Gruvbox dark + roxo**: fundo `#282828`, texto `#ebdbb2`, cinza `#928374` e destaque em roxo `#d3869b` na janela selecionada, bordas e seleção do `dmenu`.
- Para mudar o destaque, edite `col_purple` em `home/suckless/dwm/config.h` (mantido em sincronia com `config.def.h`), recompile com `sudo make clean install` e reinicie o `dwm`.
- **Fonte**: `Terminess Nerd Font` em 16px no `dwm`, `dmenu` e `st`.
- **Vim**: `.vimrc` mínimo e sem plugins — cores gruvbox/roxo, `syntax on`, números de linha, indentação de 4 espaços e autoclose de `()`, `[]`, `{}`, `""` e `''` (sem duplicar o caractere de fechamento).

## Atalhos principais do dwm

`Mod` = `Alt` (`Mod1`)

| Tecla | Ação |
| --- | --- |
| `Mod + Enter` | Abre o `st` |
| `Mod + p` | Abre o `dmenu_run` |
| `Mod + Shift + Enter` | Zoom (master / tela cheia) |
| `Mod + j` / `Mod + k` | Foca a próxima / anterior janela |
| `Mod + h` / `Mod + l` | Ajusta o tamanho da área master |
| `Mod + i` / `Mod + d` | Aumenta / diminui janelas no master |
| `Mod + Espaço` | Alterna janela flutuante |
| `Mod + Shift + Espaço` | Próximo layout |
| `Mod + b` | Mostra/oculta a barra |
| `Mod + -` / `Mod + =` / `Mod + Shift + =` | Ajusta/reseta os gaps |
| `Mod + 1..9` / `Mod + 0` | Troca de tag / mostra todas |
| `Mod + Shift + q` | Sai do dwm |

Após editar qualquer `config.h` em `~/suckless/<prog>`, rode `sudo make clean install` dentro da pasta e reinicie o `dwm` para aplicar as mudanças.
