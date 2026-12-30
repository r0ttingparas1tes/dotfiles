#!/usr/bin/env bash
set -euo pipefail

[[ $EUID -ne 0 ]] || { echo "Run as your user, not root." >&2; exit 1; }
config="${XDG_CONFIG_HOME:-$HOME/.config}"


echo "==> Enable KWallet's Secret Service"
kwriteconfig6 --file kwalletrc --group Wallet --key Enabled true
kwriteconfig6 --file kwalletrc --group org.freedesktop.secrets --key apiEnabled true

echo "==> Disable gnome-keyring for this user"
systemctl --user mask --now gnome-keyring-daemon.service gnome-keyring-daemon.socket
mkdir -p "$config/autostart"
for f in /etc/xdg/autostart/gnome-keyring-*.desktop; do
    [[ -e $f ]] || continue
    target="$config/autostart/${f##*/}"
    cp "$f" "$target"
    printf '\nHidden=true\n' >> "$target"
done

echo "==> Comment out gnome-keyring in ly's PAM config (backup: ly.bak)"
if grep -q '^[^#]*pam_gnome_keyring\.so' /etc/pam.d/ly; then
    sudo sed -i.bak '/^[^#]*pam_gnome_keyring\.so/ s/^/#/' /etc/pam.d/ly
fi
grep -q '^[^#]*pam_kwallet5\.so' /etc/pam.d/ly ||
    echo "WARNING: no pam_kwallet5.so lines in /etc/pam.d/ly" >&2

echo "Done. Set kdewallet's password to your login password, then reboot."
