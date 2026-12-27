# VIDI NODE SOLO (HiveOS)

This wrapper runs six RTX 3090 cards as user `user` on Ubuntu 22.04.
Use template `SOLO` and URL `mine.vidichain.com:9211`.
The Hive wallet field is a label only. Each GPU earns to its own local key.
Auto-claim is enabled (TN_AUTO_CLAIM=2). No pool token is used.

Before activation, provision /home/user/vidi-node (mode 0700) with the
[official miner](https://vidichain.com/mine) v0.3.6 at
dist/usr/bin/mine_8b_net, INT8 model in pack/ and fixtures.json in u4/.
Verify signatures and hashes before creating the empty verified marker there.
Keep the directory across flight sheet changes. Back up GPU-*/miner.key
and the per-GPU state securely before reinstalling HiveOS. Never publish keys.

The supervisor staggers starts by 30 seconds. Check GPU-*/miner.log for
acceptance and claim results. Hive rates are units per second. The share
counters are unused in solo mode. Build with python node/pack.py.
