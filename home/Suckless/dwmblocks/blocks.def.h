// Status do dwm via dwmblocks.
// Cada bloco usa a sintaxe do patch status2d:
//   ^b#RRGGBB^ = fundo, ^c#RRGGBB^ = texto, ^d^ = volta ao normal.
// O foreground escuro é o "polar night" do Nord (#2e3440).
static const Block blocks[] = {
	/*Ícone*/                               /*Comando*/                                      /*Intervalo*/	/*Sinal*/
	{"^b#b48ead^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/time.sh",        5,		0},
	{"^b#a3be8c^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/cpu.sh",         5,		0},
	{"^b#5e81ac^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/memory.sh",      10,		0},
	{"^b#ebcb8b^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/volume.sh",      10,		0},
	{"^b#8fbcbb^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/network.sh",     10,		0},
	{"^b#d08770^^c#2e3440^ ",               "$HOME/.config/dwmblocks/scripts/battery.sh",     20,		0},
};

// Cada script termina com um espaço na cor do bloco; o delim só volta
// às cores normais da barra antes do próximo bloco.
static char delim[] = "^d^";
static unsigned int delimLen = sizeof(delim);
