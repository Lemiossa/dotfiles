// Status do dwmblocks via dwmblocks.
// As cores dos chips vêm de ~/.config/dwmblocks/colors.conf: cada script
// imprime o prefixo ^b#RRGGBB^^c#RRGGBB^ do status2d e termina com um espaço.
// ^d^ no separador volta às cores normais da barra.
static const Block blocks[] = {
	/*Ícone*/                               /*Comando*/                                      /*Intervalo*/	/*Sinal*/
	{"", "$HOME/.config/dwmblocks/scripts/time.sh",        5,		0},
	{"", "$HOME/.config/dwmblocks/scripts/cpu.sh",         5,		0},
	{"", "$HOME/.config/dwmblocks/scripts/memory.sh",      10,		0},
	{"", "$HOME/.config/dwmblocks/scripts/volume.sh",      10,		5},
	{"", "$HOME/.config/dwmblocks/scripts/network.sh",     10,		0},
	{"", "$HOME/.config/dwmblocks/scripts/battery.sh",     20,		0},
};

// Cada script termina com um espaço na cor do bloco; o delim só volta
// às cores normais da barra antes do próximo bloco.
static char delim[] = "^d^";
static unsigned int delimLen = sizeof(delim);
