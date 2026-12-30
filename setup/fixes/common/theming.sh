#!/usr/bin/env bash
# Breeze Dark + Papirus + Bibata for GTK, Qt, COSMIC and niri. No custom colors.
set -euo pipefail

GTK_THEME="Breeze-Dark"
ICONS="Papirus-Dark"
CURSOR="Bibata-Modern-Classic"   # white version: Bibata-Modern-Ice
CURSOR_SIZE=24
COLOR_SCHEME="BreezeDark"   # KDE scheme in /usr/share/color-schemes
QT_STYLE="Breeze"

[[ $EUID -ne 0 ]] || { echo "Don't run this as root."; exit 1; }
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP="$HOME/.theme-backup-$(date +%Y%m%d-%H%M%S)"

backup() {
    [[ -e $1 ]] || return 0
    local dest="$BACKUP/${1#"$HOME"/}"
    [[ -e $dest ]] && return 0
    mkdir -p "$(dirname "$dest")"; cp -a "$1" "$dest"
}
write() { backup "$1"; mkdir -p "$(dirname "$1")"; cat > "$1"; echo "  wrote $1"; }

# change one key in an ini file and leave everything else alone
ini_set() {  # file section key value
    backup "$1"; mkdir -p "$(dirname "$1")"; touch "$1"
    local tmp; tmp=$(mktemp)
    awk -v s="[$2]" -v k="$3" -v v="$4" '
        /^\[/ { if (inside && !done) { print k "=" v; done=1 }
                inside = ($0 == s) }
        inside && index($0, "=") {
            key = substr($0, 1, index($0, "=") - 1); gsub(/[ \t]/, "", key)
            if (key == k) { if (!done) print k "=" v; done=1; next }
        }
        { print }
        END { if (!done) { if (!inside) print s; print k "=" v } }
    ' "$1" > "$tmp"
    cat "$tmp" > "$1"; rm "$tmp"
}

# ---- GTK ----
f="$HOME/.gtkrc-2.0"
backup "$f"; touch "$f"
rc_set() {  # key value
    if grep -qE "^[[:space:]]*$1[[:space:]]*=" "$f"; then
        sed -i --follow-symlinks -E "s|^([[:space:]]*$1[[:space:]]*=[[:space:]]*).*|\1$2|" "$f"
    else
        printf '%s=%s\n' "$1" "$2" >> "$f"
    fi
}
rc_set gtk-theme-name "\"$GTK_THEME\""
rc_set gtk-icon-theme-name "\"$ICONS\""
rc_set gtk-cursor-theme-name "\"$CURSOR\""
rc_set gtk-cursor-theme-size "$CURSOR_SIZE"
for v in 3.0 4.0; do
    f="$CFG/gtk-$v/settings.ini"
    ini_set "$f" Settings gtk-theme-name "$GTK_THEME"
    ini_set "$f" Settings gtk-icon-theme-name "$ICONS"
    ini_set "$f" Settings gtk-cursor-theme-name "$CURSOR"
    ini_set "$f" Settings gtk-cursor-theme-size "$CURSOR_SIZE"
    ini_set "$f" Settings gtk-application-prefer-dark-theme 1
done
I=org.gnome.desktop.interface
gsettings set $I color-scheme prefer-dark
gsettings set $I gtk-theme "$GTK_THEME"
gsettings set $I icon-theme "$ICONS"
gsettings set $I cursor-theme "$CURSOR"
gsettings set $I cursor-size $CURSOR_SIZE

# ---- Qt / KDE (what System Settings writes) ----
kg="$CFG/kdeglobals"
backup "$kg"; backup "$CFG/kcminputrc"
kset() { kwriteconfig6 --file "$kg" "$@"; }

# copy the stock Breeze Dark color groups into kdeglobals
groups=()
while IFS= read -r line; do
    if [[ $line == \[*\] ]]; then
        groups=()
        name=${line#[}; name=${name%]}
        IFS=$'\n' read -r -d '' -a parts < <(sed 's/\]\[/\n/g' <<<"$name") || true
        for part in "${parts[@]}"; do groups+=(--group "$part"); done
    elif [[ $line == *=* && ${groups[1]-} == Colors:* ]]; then
        kset "${groups[@]}" --key "${line%%=*}" "${line#*=}"
    fi
done < "/usr/share/color-schemes/$COLOR_SCHEME.colors"

kset --group General --key ColorScheme "$COLOR_SCHEME"
kset --group KDE --key widgetStyle "$QT_STYLE"
kset --group Icons --key Theme "$ICONS"
kwriteconfig6 --file "$CFG/kcminputrc" --group Mouse --key cursorTheme "$CURSOR"
kwriteconfig6 --file "$CFG/kcminputrc" --group Mouse --key cursorSize "$CURSOR_SIZE"

# ---- COSMIC ----
C="$CFG/cosmic"
echo true  | write "$C/com.system76.CosmicTheme.Mode/v1/is_dark"
echo false | write "$C/com.system76.CosmicTheme.Mode/v1/auto_switch"
echo "\"$ICONS\"" | write "$C/com.system76.CosmicTk/v1/icon_theme"
# stop COSMIC from pushing its own colors onto GTK apps
echo false | write "$C/com.system76.CosmicTk/v1/apply_theme_global"

# ---- XWayland cursor (niri side is already in modules/theme.kdl) ----
ini_set "$HOME/.icons/default/index.theme" "Icon Theme" Inherits "$CURSOR"

# ---- niri: only the two cursor values in your existing theme.kdl ----
f="$CFG/niri/modules/theme.kdl"
if [[ -f $f ]]; then
    backup "$f"
    sed -i --follow-symlinks -E \
        -e "s|^([[:space:]]*xcursor-theme[[:space:]]+)\"[^\"]*\"|\1\"$CURSOR\"|" \
        -e "s|^([[:space:]]*xcursor-size[[:space:]]+)[0-9]+|\1$CURSOR_SIZE|" "$f"
fi

echo "Done. Log out and back in. Backups (if any): $BACKUP"
