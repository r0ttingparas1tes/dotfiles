#!/bin/bash
SRC=/usr/share/dbus-1/services/org.kde.plasma.Notifications.service
DEST_DIR=~/.local/share/dbus-1/services

if [ ! -f "$SRC" ]; then
    echo "Source file not found: $SRC"
    exit 1
fi

mkdir -p "$DEST_DIR"
ln -sf "$SRC" "$DEST_DIR/org.kde.plasma.Notifications.service"

echo "Linked notifications service to $DEST_DIR."
