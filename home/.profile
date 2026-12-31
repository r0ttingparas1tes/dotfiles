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
export GTK2_RC_FILES="$XDG_CONFIG_HOME/gtk-2.0/gtkrc"
export CUDA_CACHE_PATH="$XDG_CACHE_HOME"/nv
export CUDA_DISABLE_PERF_BOOST=1

export PROTON_ENABLE_WAYLAND=1
export _JAVA_AWT_WM_NONREPARENTING=1

export EDITOR="nvim"

# export MPD_HOST="$XDG_RUNTIME_DIR/mpd"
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
# XDG_PROJECTS_DIR comes from user-dirs.dirs; fall back to ~/Projects
[ -f "$XDG_CONFIG_HOME/user-dirs.dirs" ] && . "$XDG_CONFIG_HOME/user-dirs.dirs"
export DOTFILES="${XDG_PROJECTS_DIR:-$HOME/Projects}/dotfiles"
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
# Colors for tty
if [ "$TERM" = "linux" ] || [ "$TERM" = "kmscon" ]; then
    source "$DOTFILES/resources/colors.sh"
fi

[ -f "$CARGO_HOME/env" ] && \
    . "$CARGO_HOME/env"

. "/home/jazmin/.local/share/cargo/env"
