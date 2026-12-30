#!/usr/bin/env bash
app_id=tmux-main

id=$(niri msg --json windows |
    jq -r --arg app "$app_id" 'first(.[] | select(.app_id == $app) | .id) // empty')

if [[ -n $id ]]; then
    exec niri msg action focus-window --id "$id"
fi

exec foot --app-id="$app_id" \
    systemd-run --user --scope --quiet \
    tmux new-session -A -s main
