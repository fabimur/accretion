# Accretion for the interactive shell: zsh-syntax-highlighting,
# zsh-autosuggestions, fzf and file-type colors.
#
# Source this AFTER zsh-syntax-highlighting, which declares its style table when
# it loads. Commands are bold green, keywords pink, strings green, options
# lavender, paths underlined, errors coral.

# File types for eza, ls and completion: directories bold blue, symlinks mint,
# executables bold green, sockets bold pink.
export LS_COLORS='di=1;34:ln=36:so=1;35:pi=33:ex=1;32:bd=1;33:cd=1;33:su=30;41:sg=30;46:tw=30;42:ow=30;43'

typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#555357'
ZSH_HIGHLIGHT_STYLES[default]='fg=#dbd7d2'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#ef796e'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=#f3a8c0'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[suffix-alias]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[global-alias]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[command]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[hashed-command]='fg=#a8de9c,bold'
ZSH_HIGHLIGHT_STYLES[precommand]='fg=#a8de9c,bold,italic'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[autodirectory]='fg=#9cc0f0,underline'
ZSH_HIGHLIGHT_STYLES[path]='fg=#dbd7d2,underline'
ZSH_HIGHLIGHT_STYLES[path_pathseparator]='fg=#a8a5aa,underline'
ZSH_HIGHLIGHT_STYLES[path_prefix]='fg=#dbd7d2'
ZSH_HIGHLIGHT_STYLES[globbing]='fg=#f6bf72'
ZSH_HIGHLIGHT_STYLES[history-expansion]='fg=#f6bf72'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#bba7f2'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#bba7f2'
ZSH_HIGHLIGHT_STYLES[back-quoted-argument]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#a8de9c'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#a8de9c'
ZSH_HIGHLIGHT_STYLES[dollar-quoted-argument]='fg=#a8de9c'
ZSH_HIGHLIGHT_STYLES[rc-quote]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[dollar-double-quoted-argument]='fg=#f3dc8a'
ZSH_HIGHLIGHT_STYLES[back-double-quoted-argument]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[back-dollar-quoted-argument]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[assign]='fg=#dbd7d2'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=#90d9cd'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#86848a,italic'
ZSH_HIGHLIGHT_STYLES[arg0]='fg=#a8de9c,bold'

# fzf: graphite surfaces, peach for the prompt, pointer and matches.
export FZF_DEFAULT_OPTS="--color=bg:-1,bg+:#222122,fg:#a8a5aa,fg+:#f3eee7,hl:#f6bf72,hl+:#f6bf72 \
--color=border:#3a393b,header:#bba7f2,gutter:-1,info:#86848a,label:#a8a5aa,marker:#a8de9c \
--color=pointer:#f6bf72,prompt:#f6bf72,query:#dbd7d2,separator:#2d2c2d,scrollbar:#3a393b,spinner:#90d9cd"
