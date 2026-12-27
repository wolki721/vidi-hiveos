#!/usr/bin/env bash
# Never evaluate user input or store a pool token in the flight sheet.
if [[ ${CUSTOM_URL:-} != mine.vidichain.com:9211 || ${CUSTOM_TEMPLATE:-} != SOLO ]]; then
    echo "Expected Node SOLO, template SOLO and endpoint mine.vidichain.com:9211"
    return 1
fi
printf '%s\n' "$CUSTOM_URL" > "$CUSTOM_CONFIG_FILENAME"
