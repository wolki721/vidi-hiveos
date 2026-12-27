#!/usr/bin/env bash
# Never evaluate user input or store a pool token in the flight sheet.
if [[ ${CUSTOM_URL:-} != 162.19.84.16:9232 || ${CUSTOM_TEMPLATE:-} != SOLO ]]; then
    echo "Expected NurseryPool SOLO, template SOLO and endpoint 162.19.84.16:9232"
    return 1
fi
printf '%s\n' "$CUSTOM_URL" > "$CUSTOM_CONFIG_FILENAME"
