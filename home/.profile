# ~/.profile

# --------------------
# XDG Base Directories
# --------------------
export XDG_CONFIG_HOME="$HOME/.config"
export XDG_DATA_HOME="$HOME/.local/share"
export XDG_CACHE_HOME="$HOME/.cache"
export XDG_STATE_HOME="$HOME/.local/state"

# ----------------
# Session / System
# ----------------
# export SSH_AUTH_SOCK="$XDG_RUNTIME_DIR/gcr/ssh"
export GTK2_RC_FILES="$XDG_CONFIG_HOME/gtk-2.0/gtkrc"

export PROTON_ENABLE_WAYLAND=1
export _JAVA_AWT_WM_NONREPARENTING=1
export CUDA_DISABLE_PERF_BOOST=1

export EDITOR="nvim"

export MPD_HOST="$XDG_RUNTIME_DIR/mpd"

# ----------------
# Development
# ----------------
export DOTNET_CLI_HOME="$XDG_DATA_HOME/dotnet"

export GOPATH="$XDG_DATA_HOME/go"

export CARGO_HOME="$XDG_DATA_HOME/cargo"
export RUSTUP_HOME="$XDG_DATA_HOME/rustup"

export PYTHONUSERBASE="$XDG_DATA_HOME/python"

export PARALLEL_HOME="$XDG_CONFIG_HOME/parallel"
export DOCKER_CONFIG="$XDG_CONFIG_HOME/docker"

export NPM_CONFIG_INIT_MODULE="$XDG_CONFIG_HOME/npm/config/npm-init.js"
export NPM_CONFIG_CACHE="$XDG_CACHE_HOME/npm"

export PYLINTHOME="$XDG_CACHE_HOME/pylint"

# ----------------
# Personal
# ----------------
export DOTFILES="$HOME/repos/dotfiles"
export DOTCONF="$DOTFILES/home/.config"

# ----------------
# PATH
# ----------------
case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) export PATH="$HOME/.local/bin:$PATH" ;;
esac

# ----------------
# Optional sources
# ----------------
[ -f "$DOTFILES/resources/colors/colors-tty.sh" ] && \
    . "$DOTFILES/resources/colors/colors-tty.sh"

[ -f "$CARGO_HOME/env" ] && \
    . "$CARGO_HOME/env"
