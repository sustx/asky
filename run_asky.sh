#!/bin/bash


find src/ -maxdepth 1 -name "*.py" | while read -r file; do
    filename=$(basename "$file")
    action="cd projectos/asky/src/ && uv run $filename"
    osascript -e "tell application \"Terminal\" to do script \"$action\""
done