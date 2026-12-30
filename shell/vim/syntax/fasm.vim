" Vim syntax file for flat assembler (fasm)
" Files: *.asm, *.inc

if exists("b:current_syntax")
	finish
endif

syntax case ignore

" Comentários
syntax match fasmComment ";.*$"
syntax region fasmComment start=";/" end="/=" contained

" Strings
syntax region fasmString start=+'+' end=+'+' skip='\\\\.'
syntax region fasmString start='"' end='"' skip='\\\\.'

" Números
syntax match fasmNumber "\b0[xX][0-9a-fA-F]+\b"
syntax match fasmNumber "\b[0-9][0-9a-fA-F]*h\b"
syntax match fasmNumber "\b0[bB][01]+\b"
syntax match fasmNumber "\b[01]+b\b"
syntax match fasmNumber "\b[0-9]+\b"

" Rótulos (label: no início da linha)
syntax match fasmLabel "^\s*\w\+:"

" Registradores x86/x86-64 (comuns)
syntax keyword fasmRegister al bl cl dl ah bh ch dh
syntax keyword fasmRegister ax bx cx dx si di bp sp
syntax keyword fasmRegister eax ebx ecx edx esi edi ebp esp eip
syntax keyword fasmRegister rax rbx rcx rdx rsi rdi rbp rsp rip r8 r9 r10 r11 r12 r13 r14 r15
syntax keyword fasmRegister es cs ss ds gs fs
syntax keyword fasmRegister cr0 cr2 cr3 cr4 dr0 dr1 dr2 dr3 dr6 dr7
syntax keyword fasmRegister st st0 st1 st2 st3 st4 st5 st6 st7
syntax keyword fasmRegister mm0 mm1 mm2 mm3 mm4 mm5 mm6 mm7
syntax keyword fasmRegister xmm0 xmm1 xmm2 xmm3 xmm4 xmm5 xmm6 xmm7 xmm8 xmm9 xmm10 xmm11 xmm12 xmm13 xmm14 xmm15
syntax keyword fasmRegister ymm0 ymm1 ymm2 ymm3 ymm4 ymm5 ymm6 ymm7 ymm8 ymm9 ymm10 ymm11 ymm12 ymm13 ymm14 ymm15

" Instruções x86/x86-64 (principais)
syntax keyword fasmInstruction mov movsx movzx movsxd
syntax keyword fasmInstruction push pop pushad popad pushf popf pushfd popfd
syntax keyword fasmInstruction add adc sub sbb inc dec neg cmp
syntax keyword fasmInstruction and or xor not shl shr sal sar rol ror rcl rcr
syntax keyword fasmInstruction test bts btr btc bsr bsf
syntax keyword fasmInstruction jmp je jne jz jnz js jns jg jge jl jle ja jae jb jbe jo jno jp jnp
syntax keyword fasmInstruction call ret retn retf lo loop loopz loopnz jcxz jrcxz
syntax keyword fasmInstruction int int3 int1 into bound
syntax keyword fasmInstruction nop hlt cli sti clc stc cmc wait
syntax keyword fasmInstruction enter leave
syntax keyword fasmInstruction imul idiv div mul cdq cbw cwde cwd xchg xadd cmpxchg
syntax keyword fasmInstruction rdtsc rdtscp cpuid syscall sysenter sysexit
syntax keyword fasmInstruction cmovo cmovno cmovc cmovnc cmovz cmovnz cmovs cmovns cmovl cmovnge cmovle cmovng cmovb cmovnb cmova cmovna cmovbe cmovae
syntax keyword fasmInstruction seto setno setc setnc setz setnz sets setns setl setnge setle setng setb setnb seta setna setbe setae
syntax keyword fasmInstruction fld fst fstp fild fist fistp fadd fsub fmul fdiv fsqrt fchs fcom fcomp ftst fxch fldpi fldz fld1 fprem frndint fsin fcos fptan fpatan fscale fxtract fsave frstor finit
syntax keyword fasmInstruction movd movq movdqu movdqa movntdq movntps movq2dq movdq2d
syntax keyword fasmInstruction addps addss subps subss mulps mulss divps divss sqrtps sqrtss maxps maxss minps minss
syntax keyword fasmInstruction andps andnps orps xorps cmpeqps cmpltps cmpleps cmpneqps cmpnltps cmpnleps cmpordps cmpunordps
syntax keyword fasmInstruction cvtpi2ps cvtps2pi cvtsi2ss cvtss2si cvttss2si cvtps2pd cvtpd2ps cvtsd2ss cvtss2sd cvttsd2si cvtsd2si
syntax keyword fasmInstruction movups movss movups movlps movhps movlhps movhlps unpcklps unpckhps shufps
syntax keyword fasmInstruction ldmxcsr stmxcsr fxsave fxrstor xsave xrstor clflush mfence sfence lfence
syntax keyword fasmInstruction prefetch prefetchnta prefetht0 prefetht1 prefetht2 prefetchw
syntax keyword fasmInstruction vmovups vmovupd vmovsd vmovss vmovaps vmovapd vmovntps vmovntpd vmovntdqa
syntax keyword fasmInstruction vaddps vaddpd vaddss vaddsd vsubps vsubpd vsubss vsubsd vmulps vmulpd vmulss vmulsd vdivps vdivpd vdivss vdivsd vsqrtps vsqrtpd vsqrtss vsqrtd
syntax keyword fasmInstruction vmaxps vmaxpd vmaxss vmaxsd vminps vminpd vminss vminsd
syntax keyword fasmInstruction vandps vandpd vandnps vandnp vorps vorpd vxorps vxorpd
syntax keyword fasmInstruction vcmpeqps vcmpeqpd vcmpltps vcmpltpd vcmpleps vcmplepd vcmpneqps vcmpneqpd vcmpnltps vcmpnltpd vcmpnleps vcmpnlepd vcmpordps vcmpordpd vcmpunordps vcmpunordpd
syntax keyword fasmInstruction vcomiss vcomisd vucomiss vucomisd
syntax keyword fasmInstruction vcvtps2pd vcvtpd2ps vcvtss2sd vcvtsd2ss vcvtsi2ss vcvtsi2sd cvttss2si cvttsd2si vcvttps2dq cvttpd2dq cvtdq2ps cvtdq2pd
syntax keyword fasmInstruction vinsertps vinsertf128 vextractps vextractf128 vbroadcastss vbroadcastsd vbroadcastf128 vpermilps vpermilpd vpermq
syntax keyword fasmInstruction vpblendw vpblendd vblendps vblendpd vblendvps vblendvpd vpinsrb vpinsrd vpinsrq vpextrb vpextrd vpextrq
syntax keyword fasmInstruction vpaddb vpaddw vpaddd vpaddq vpsubb vpsubw vpsubd vpsubq
syntax keyword fasmInstruction vpminub vpminuw vpminud vpmaxub vpmaxuw vpmaxud
syntax keyword fasmInstruction vpmulhw vpmullw vpmuludq vpmulld vpmaddwd vpmaddubsw
syntax keyword fasmInstruction vpavgb vpavgw vpcmpb vpcmpw vpcmpd vpcmpq vpcmpgtb vpcmpgtw vpcmpgtd vpcmpgtq vpcmpeqb vpcmpeqw vpcmpeqd vpcmpeqq
syntax keyword fasmInstruction vpslldq vpsrldq vpsllw vpslld vpsllq vpsraw vpsrad vpsrlw vpsrld vpsrlq
syntax keyword fasmInstruction vaesenc vaesdec vaeskeygenassist vaesimc vpclmulqdq
syntax keyword fasmInstruction vshufps vshufpd vpunpckhps vpunpcklps vpermq vextracti32x4 vinserti32x4
syntax keyword fasmInstruction vbroadcasti128 vbroadcasti32x4 vbroadcasti64x2 vextracti64x2 vinserti64x2
syntax keyword fasmInstruction vzeroall vzeroupper
syntax keyword fasmInstruction vpgatherdd vpgatherqd vpgatherdq vpgatherqq vscatterdd vscatterqd vscatterdq vscatterqq
syntax keyword fasmInstruction xabort xbegin xend xtest xgetbv xsetbv
syntax keyword fasmInstruction clzero clflushopt clwb

" Diretivas fasm
syntax keyword fasmDirective format use16 use32 use64
syntax keyword fasmDirective segment section org
syntax keyword fasmDirective struc ends
syntax keyword fasmDirective macro endm endmacro rept irp irps
syntax keyword fasmDirective db dw dd dq dt do resb resw resd resq rest
syntax keyword fasmDirective include file
syntax keyword fasmDirective match forward equ purge virtual end virtual load store
syntax keyword fasmDirective if ifeq ifne ifused ifndef ifdef else end if
syntax keyword fasmDirective public extrn export import
syntax keyword fasmDirective elementsof typeof size of where fix align
syntax keyword fasmDirective namespace end namespace struct end struct union end union
syntax keyword fasmDirective assembly setlocal setglobal assert display

highlight link fasmComment Comment
highlight link fasmString String
highlight link fasmNumber Number
highlight link fasmLabel Identifier
highlight link fasmRegister Special
highlight link fasmInstruction Statement
highlight link fasmDirective PreProc

let b:current_syntax = "fasm"
