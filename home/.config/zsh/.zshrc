# ~/.config/zsh/.zshrc

# ----------------
# Interactive shell only
# ----------------
[[ -o interactive ]] || return

# ----------------
# Prompt
# ----------------
PS1='[%n@%m %1~]%% '
# PS1='[\u@\h \W]\$ '

if command -v starship >/dev/null 2>&1; then
    eval "$(starship init zsh)"
fi

# ----------------
# Shell options
# ----------------
setopt auto_pushd

# History directory (HISTFILE is set in .zshenv)
[ -d "${HISTFILE:h}" ] || mkdir -p "${HISTFILE:h}"


# ----------------
# Completion
# ----------------

# I dont know if i need this or not
# zstyle :compinstall filename "$DOTCONF/zsh/.zshrc"

# Completion menu
zstyle ':completion:*' menu select

# Case-insensitive completion
zstyle ':completion:*' matcher-list \
    '' \
    'm:{a-zA-Z}={A-Za-z}' \
    'r:|[._-]=* r:|=*' \
    'l:|=* r:|=*'

# Completion cache location
zstyle ':completion:*' cache-path "$XDG_CACHE_HOME/zsh/zcompcache"

[ -d "$XDG_CACHE_HOME/zsh" ] || \
    mkdir -p "$XDG_CACHE_HOME/zsh"


autoload -U compinit
compinit -u -d "$XDG_CACHE_HOME/zsh/zcompdump-$ZSH_VERSION"

# Include hidden files in completion (must come after compinit)
_comp_options+=(globdots)

zmodload zsh/complist

# ----------------
# Shared configs
# ----------------
[ -f "$DOTCONF/shells/.aliases" ] && \
    . "$DOTCONF/shells/.aliases"

[ -f "$DOTCONF/shells/.functions" ] && \
    . "$DOTCONF/shells/.functions"

[ -f "$DOTCONF/zsh/.keybinds" ] && \
    . "$DOTCONF/zsh/.keybinds"


# ----------------
# Startup programs
# ----------------


