#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
source ./h-manifest.conf
[[ $(cat "$CUSTOM_CONFIG_FILENAME") == 162.19.84.16:9232 ]] || exit 1
mkdir -p "$(dirname "$CUSTOM_LOG_BASENAME")" /run/hive
touch /run/hive/MINER_RUN
exec > >(tee -a "$CUSTOM_LOG_BASENAME.log") 2>&1
unset LD_LIBRARY_PATH NP_VIDI_RACINE NP_VIDI_POOL
if [[ $EUID == 0 ]]; then
    exec setpriv --reuid=user --regid="$(id -g user)" --init-groups --reset-env /usr/bin/python3 -I -u "$PWD/solo.py"
fi
exec /usr/bin/python3 -I -u "$PWD/solo.py"
