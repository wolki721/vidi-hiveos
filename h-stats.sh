#!/usr/bin/env bash
khs=0
stats=null
np_file=/home/user/nurserypool/vidi-mineur/run/hive-solo.json
if [[ -f $np_file ]] && (( $(date +%s) - $(stat -c %Y "$np_file") < 45 )); then
    stats=$(jq -c 'select(.hs|type=="array")' "$np_file" 2>/dev/null) || stats=null
    stats=${stats:-null}
    khs=$(jq -r '(.hs // [] | add // 0) / 1000' <<< "$stats")
fi
unset np_file
