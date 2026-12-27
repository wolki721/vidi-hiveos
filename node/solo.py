"""HiveOS supervisor for six local VIDI CUDA miners."""
import fcntl
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import re
import signal
import subprocess
import threading
import time

BASE = Path("/home/user/vidi-node")
MINER = BASE / "dist/usr/bin/mine_8b_net"
STATS = BASE / "hive-solo.json"
STOP = BASE / "stop"
RATE = re.compile(r"M8NET stats: \d+ units/\d+s \(([0-9.]+) u/s,")
shutdown = threading.Event()


def environment(index, uuid, folder):
    return dict(PATH="/usr/local/cuda/bin:/usr/bin:/bin", HOME="/home/user",
                LANG="C.UTF-8", CUDA_VISIBLE_DEVICES=uuid,
                TN_PACK_DIR=str(BASE / "pack"), TN_U4DIR=str(BASE / "u4"),
                TN_NODE_RPC="mine.vidichain.com:9211", TN_NODE_TLS="1",
                TN_NODE_PIN="7160bc1e0de91079,1e7104982aa9584a,d071ca02389d3e92",
                TN_MINER_ID="vidi-" + uuid[4:16], TN_AUTO_CLAIM="2",
                TN_KEY=str(folder / "miner.key"), TN_STOP_FILE=str(STOP),
                TN_MINER_RPC=f"127.0.0.1:{9121 + index}")


def monitor(stream, folder, rates, index):
    handler = RotatingFileHandler(folder / "miner.log", maxBytes=2000000, backupCount=1)
    logger = logging.getLogger(str(index))
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    try:
        for line in stream:
            logger.info("%s", line.rstrip())
            match = RATE.search(line)
            if match:
                rates[index] = time.monotonic(), float(match[1])
    finally:
        logger.removeHandler(handler)
        handler.close()


def run(lock):
    if not (BASE / "verified").is_file():
        raise RuntimeError("Verify model and binary before starting")
    cards = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=uuid", "--format=csv,noheader"], text=True
    ).splitlines()
    if len(cards) != 6 or len(set(cards)) != 6 or not all(
            re.fullmatch(r"GPU-[a-fA-F0-9-]{36}", c) for c in cards):
        raise RuntimeError("Expected six distinct NVIDIA cards")
    jobs = []
    rates = [(0, 0)] * len(cards)
    start = time.monotonic()
    next_start = start
    STOP.unlink(missing_ok=True)
    try:
        while not shutdown.is_set():
            now = time.monotonic()
            for i, proc in enumerate(jobs):
                if proc.poll() is not None:
                    raise RuntimeError(f"GPU {i} exited ({proc.returncode}), see {BASE / cards[i]}/miner.log")
            if len(jobs) < len(cards) and now >= next_start:
                available = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1])
                if available < 9500000:
                    print("Waiting for available RAM before next GPU")
                else:
                    i = len(jobs)
                    folder = BASE / cards[i]
                    folder.mkdir(mode=0o700, exist_ok=True)
                    if (folder / "initialized").exists() and not (folder / "miner.key").is_file():
                        raise RuntimeError("Restore missing miner key before restarting")
                    proc = subprocess.Popen(
                        [MINER, "--backend", "cuda"], cwd=folder,
                        env=environment(i, cards[i], folder), pass_fds=(lock.fileno(),),
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        text=True, errors="replace")
                    jobs.append(proc)
                    threading.Thread(target=monitor, args=(proc.stdout, folder, rates, i),
                                     daemon=True).start()
                    print("Starting GPU", i)
                next_start = now + 30
            for card in cards[:len(jobs)]:
                folder = BASE / card
                if (folder / "miner.key").is_file() and not (folder / "initialized").exists():
                    (folder / "initialized").touch()
            speeds = [speed if now - stamp < 120 else 0 for stamp, speed in rates]
            data = dict(hs=speeds, hs_units="hs", algo="vidi", ver="1.1.0",
                        uptime=int(now-start), ar=[0, 0])
            tmp = STATS.with_suffix(".tmp")
            tmp.write_text(json.dumps(data))
            tmp.replace(STATS)
            print("VIDI NODE SOLO units/s", speeds)
            shutdown.wait(10)
    finally:
        STOP.touch()
        STATS.unlink(missing_ok=True)
        deadline = time.monotonic() + 12
        for proc in jobs:
            try:
                proc.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                proc.terminate()
        for proc in jobs:
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    os.umask(0o077)
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, lambda *_: shutdown.set())
    with (BASE / "solo.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(handle)
