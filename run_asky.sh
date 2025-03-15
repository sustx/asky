#!/bin/bash

COMMAND="cd projectos/asky/src/ && uv run asr.py"
osascript -e "tell application \"Terminal\" to do script \"$COMMAND\""

COMMAND="cd projectos/asky/src && uv run genny.py"
osascript -e "tell application \"Terminal\" to do script \"$COMMAND\""

COMMAND="cd projectos/asky/src && uv run speaky.py"
osascript -e "tell application \"Terminal\" to do script \"$COMMAND\""