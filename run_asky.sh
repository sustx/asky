#!/bin/bash


find "src/" -name "*.py" | while read -r file; do
    filename=$(basename "$file")
    action="cd projectos/asky/src/ && uv run $filename"
    osascript -e "tell application \"Terminal\" to do script \"$action\""
done