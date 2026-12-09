#!/usr/bin/env bash

set -u

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
INSTALLER="$SCRIPT_DIR/install_assets.py"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: Python 3 is required."
    read -r -p "Press Enter to close..."
    exit 1
fi

if [ ! -f "$INSTALLER" ]; then
    echo "Error: install_assets.py was not found."
    read -r -p "Press Enter to close..."
    exit 1
fi

if command -v zenity >/dev/null 2>&1; then
    SOURCE_DIR="$(zenity --file-selection \
        --directory \
        --title="Select Extracted PS4 CUSA13351 Folder")" || exit 0
else
    echo "Alternate English Dub Restoration"
    echo
    read -r -p "Enter the path to your extracted CUSA13351 folder: " SOURCE_DIR
fi

if [ -z "$SOURCE_DIR" ]; then
    exit 0
fi

echo
echo "Alternate English Dub Restoration"
echo "PS4 Asset Installation"
echo "================================"
echo

python3 "$INSTALLER" "$SOURCE_DIR"
RESULT=$?

echo

if [ "$RESULT" -eq 0 ]; then
    echo "Installer finished."
else
    echo "Installation failed. Review the messages above."
fi

read -r -p "Press Enter to close..."

exit "$RESULT"
