#!/usr/bin/env bash
set -e

CONFIG_DIR="/etc/nvidia/nvidia-application-profiles-rc.d"
CONFIG_FILE="$CONFIG_DIR/50-limit-free-buffer-pool-in-wayland-compositors.json"

# Create directory
sudo mkdir -p "$CONFIG_DIR"

# Write configuration
sudo tee "$CONFIG_FILE" > /dev/null <<'EOF'
{
    "rules": [
        {
            "pattern": {
                "feature": "procname",
                "matches": "niri"
            },
            "profile": "Limit Free Buffer Pool On Wayland Compositors"
        }
    ],
    "profiles": [
        {
            "name": "Limit Free Buffer Pool On Wayland Compositors",
            "settings": [
                {
                    "key": "GLVidHeapReuseRatio",
                    "value": 0
                }
            ]
        }
    ]
}
EOF

echo "NVIDIA application profile successfully installed."

