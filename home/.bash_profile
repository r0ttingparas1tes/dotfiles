# ~/.bash_profile

# ----------------
# Shared environment
# ----------------
[ -f "$HOME/.profile" ] && . "$HOME/.profile"

# ----------------
# Bash settings
# ----------------
export BASH_COMPLETION_USER_FILE="$XDG_CONFIG_HOME/bash-completion/bash_completion"

export HISTFILE="$XDG_STATE_HOME/bash/history"

# ----------------
# History setup
# ----------------
histdir="${HISTFILE%/*}"

[ -d "$histdir" ] || mkdir -p "$histdir"
[ -f "$HISTFILE" ] || touch "$HISTFILE"

# ----------------
# Interactive shell
# ----------------
[ -f "$HOME/.bashrc" ] && . "$HOME/.bashrc"
. "/home/jazmin/.local/share/cargo/env"
