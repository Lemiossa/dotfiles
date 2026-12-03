# Dotfiles Test Harness

Programas para testar **todos os dotfiles** em **diferentes ambientes** (Docker por
distro e QEMU para sessão gráfica completa), rodando a suíte em cada ambiente.

## O que testa

Cada dotfile do repo é coberto por casos de teste (`test_harness/test_cases.py`):

| Categoria | Dotfiles | O que verifica |
|---|---|---|
| `shell` | `.bash_profile`, `.bashrc`, `.profile` | `bash -n`, aliases, `PATH` |
| `vim` | `.vimrc` | `source`, colorscheme nord |
| `dwmblocks` | `colors.conf` + 6 scripts (`battery`, `cpu`, `memory`, `network`, `time`, `volume`) | sintaxe `sh -n`, execução, cores |
| `suckless` | `dwm`, `st`, `dmenu`, `dwmblocks` | `make` compila, binário existe, terminfo `st`, patches |
| `root` | `etc/emptty/conf`, `usr/local/bin/disable-emptty-getty`, `usr/share/xsessions/dwm.desktop` | sessão dwm, sintaxe, desktop válido |
| `config` | `mpd.conf`, `ncmpcpp/config`, `picom.conf` | arquivo não vazio |
| `local` | `set-wallpaper`, `autostart.sh`, `nord.png` | sintaxe, existência |

## Arquitetura (ai-system-architecture)

```
orquestrador -> ambientes (docker/local) -> casos de teste -> agregador de resultados
```

- **Roteamento por custo (ai-cost-optimization):** testes rápidos (sintaxe/arquivo)
  rodam primeiro no host local; testes caros (compilação `make`) só rodam por distro
  no Docker se as dependências rápidas passaram.
- **Cache:** resultado de cada (ambiente, dotfile, teste) é guardado com hash do
  conteúdo do dotfile + comando/expectativa. Re-execuções pulam o que já passou.
- **Fallback:** se o Docker estiver indisponível, a fase local ainda roda e o
  relatório mostra o que foi (e não foi) possível validar.

## Ambientes suportados (Docker)

Todos definidos em `test_harness/environments.py`, espelhando `docs/install/`:

- `alpine-3.24` (doas, openrc)
- `arch` (sudo, systemd)
- `debian-trixie` (sudo, systemd)
- `ubuntu-26.04` (sudo, systemd)
- `fedora-42` (sudo, systemd)
- `void-latest` (sudo, runit)

Cada imagem instala o conjunto de pacotes do guia de instalação da distro e monta
`test_harness/rootfs` (espelho dos locais de instalação) em `/rootfs`.

## Como usar

```bash
# 1) Apenas testes rápidos no host local (sem Docker) — sempre funciona:
./test_harness/run_tests.sh --local --fast-only

# 2) Matriz completa em TODOS os ambientes Docker (requer Docker com acesso ao socket):
./test_harness/run_tests.sh

# 3) Distros específicas:
./test_harness/run_tests.sh --env alpine-3.24 --env arch --env void-latest

# 4) Pular compilação (apenas sintaxe/arquivos) em todos:
./test_harness/run_tests.sh --fast-only

# 5) Ignorar cache e re-executar tudo:
./test_harness/run_tests.sh --force

# 6) Relatório em JSON:
./test_harness/run_tests.sh --report-out test_harness/results/report.json
```

Opções: `--env`, `--local`, `--force`, `--fast-only`, `--verbose`, `--report-out`.

## QEMU (sessão gráfica completa)

`test_harness/qemu/qemu_test.sh` prepara discos e ISOs por distro para validar a
sessão gráfica de verdade (X11 + dwm + dwmblocks + autostart + emptty), algo que
contêineres não reproduzem totalmente.

```bash
./test_harness/test_harness/qemu/qemu_test.sh          # todas as distros
./test_harness/test_harness/qemu/qemu_test.sh alpine-3.24  # uma distro
```

Após instalar o SO na VM, rode dentro dela:
`test_harness/qemu/in_guest_test.sh`

Requisitos: `qemu-system-x86_64` (não instalado neste host Alpine). Se ausente, o
script avisa e sai com código 0.

## Resultados

- Saída resumida no terminal (ex.: `pass=32 fail=4`).
- Relatório JSON em `test_harness/results/report.json`.
- Cache em `test_harness/results/cache/`.
- Código de saída: `0` se tudo passou, `1` se houver falha/erro.

## Pré-requisitos para a matriz completa

- Docker daemon acessível pelo usuário (adicione o usuário ao grupo `docker` ou
  rode com privilégios). Sem isso, apenas a fase local roda.
- Para compilar suckless nos contêineres: as imagens já instalam `gcc`, `make`,
  `libX11-dev`, `libXft-dev`, `pkg-config`, `ncurses` (`tic`).
