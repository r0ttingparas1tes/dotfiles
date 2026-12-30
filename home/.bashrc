# ~/.bashrc

# ----------------------
# Interactive shell only
# ----------------------
[[ $- != *i* ]] && return

# ----------------
# Prompt
# ----------------
PS1='[\u@\h \W]\$ '
if command -v starship &> /dev/null; then
    eval "$(starship init bash)"
fi

# --------------
# Completion
# --------------
[[ $PS1 && -f /usr/share/bash-completion/bash_completion ]] && \
   . /usr/share/bash-completion/bash_completion

# ----------------
# Shared configs
# ----------------
# Non-login shells may not have the shared environment yet
[ -n "$DOTCONF" ] || { [ -f "$HOME/.profile" ] && . "$HOME/.profile"; }

[ -f "$DOTCONF/shells/.aliases" ] && \
    . "$DOTCONF/shells/.aliases"

[ -f "$DOTCONF/shells/.functions" ] && \
    . "$DOTCONF/shells/.functions"

# ----------------
# Startup programs
# ----------------
command -v hyfetch >/dev/null 2>&1 && hyfetch --ascii-file "$(~/.config/fastfetch/logo.sh)"
. "/home/jazmin/.local/share/cargo/env"
