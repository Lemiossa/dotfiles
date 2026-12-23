" Configuração básica do Vim — gruvbox dark com destaque em roxo

set background=dark
set number
set tabstop=4
set shiftwidth=4
set softtabstop=4
set expandtab
set autoindent
filetype plugin indent on
syntax on

" Paleta gruvbox dark (destaque: bright purple #d3869b)
highlight Normal       ctermbg=235 ctermfg=223 guibg=#282828 guifg=#ebdbb2
highlight Comment      ctermfg=245             guifg=#928374
highlight Constant     ctermfg=214             guifg=#fabd2f
highlight Identifier   ctermfg=212             guifg=#d3869b
highlight Statement    ctermfg=212             guifg=#d3869b
highlight PreProc      ctermfg=166             guifg=#d79921
highlight Type         ctermfg=142             guifg=#b8bb26
highlight Special      ctermfg=108             guifg=#8ec07c
highlight Error        ctermbg=124 ctermfg=203 guibg=#cc241d guifg=#fb4934
highlight Todo         ctermbg=235 ctermfg=212 guibg=#282828 guifg=#d3869b
highlight CursorLine   ctermbg=237             guibg=#32302f
highlight LineNr       ctermfg=245             guifg=#928374
highlight StatusLine   ctermbg=235 ctermfg=212 guibg=#282828 guifg=#d3869b
highlight StatusLineNC ctermbg=235 ctermfg=245 guibg=#282828 guifg=#928374
highlight Visual       ctermbg=212 ctermfg=235 guibg=#d3869b guifg=#282828
highlight Pmenu        ctermbg=235 ctermfg=223 guibg=#282828 guifg=#ebdbb2
highlight PmenuSel     ctermbg=212 ctermfg=235 guibg=#d3869b guifg=#282828
highlight Search       ctermbg=212 ctermfg=235 guibg=#d3869b guifg=#282828

" Autoclose de pares (não duplica se o caractere de fechamento já estiver à frente)
function! s:AutoOpen(open, close)
    let l:line = getline('.')
    let l:col = col('.') - 1
    if l:col < strlen(l:line) && l:line[l:col] ==# a:close
        return "\<Right>"
    endif
    return a:open . a:close . "\<Left>"
endfunction

function! s:AutoClose(close)
    let l:line = getline('.')
    let l:col = col('.') - 1
    if l:col < strlen(l:line) && l:line[l:col] ==# a:close
        return "\<Right>"
    endif
    return a:close
endfunction

inoremap <expr> ( <SID>AutoOpen('(', ')')
inoremap <expr> ) <SID>AutoClose(')')
inoremap <expr> [ <SID>AutoOpen('[', ']')
inoremap <expr> ] <SID>AutoClose(']')
inoremap <expr> { <SID>AutoOpen('{', '}')
inoremap <expr> } <SID>AutoClose('}')
inoremap <expr> " <SID>AutoOpen('"', '"')
inoremap <expr> ' <SID>AutoOpen("'", "'")
