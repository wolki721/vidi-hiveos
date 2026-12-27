"""Foreground HiveOS adapter for the owner's locally installed NurseryPool kit."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from urllib.request import Request, urlopen

BASE = Path("/home/user/nurserypool/vidi-mineur")
STATS = BASE / "run/hive-solo.json"
ENDPOINT = "162.19.84.16:9232"
MINER_SHA = "94fed10cc3cd39353ab6c9af6d815306c4b04d00c010d5285e8c37181b606e2c"
PACK_SHA = "f9cf81652ff715b28f47a152f5384aaddd8239851ba6faf1e93df78d49908434"


def load_kit():
    if os.getuid() == 0:
        raise RuntimeError("Run as the HiveOS user")
    for name, digest in {
        "vidi_kit.py": "a459f3198c6c468f2360cb51a338425297e80dc148b9cab10b81960093659d19",
        "vidi_textes.py": "5363cd3cfab6a0e6c0199c83a1f7a0011027258d1100c80c55e44b5c6308136e",
    }.items():
        if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != digest:
            raise RuntimeError("Expected NurseryPool kit 1.2.3")
    sys.path.insert(0, str(BASE))
    import vidi_kit
    return vidi_kit


def check_pool(k):
    account = k.moi()
    request = Request("https://network.vidichain.com/node-status.json",
                      headers={"User-Agent": "npvidi/1.0.1 HiveOS"})
    with urlopen(request, timeout=12) as response:
        status = json.load(response)
    height = int(account["pool"]["hauteur"])
    tip = int(status["tip"]["height"])
    print(f"NurseryPool {height}, VIDI {tip}")
    if account.get("suspendu") or abs(time.time() - int(status["ts"])) > 600 or abs(height - tip) > 10:
        raise RuntimeError("Pool unavailable or chain heights diverge. Do not switch miners.")


def prepare(k):
    if k.bloquant(k.verifier()):
        raise RuntimeError("Kit hardware or disk check failed")
    check_pool(k)
    m = k.manifeste()
    solo = m["reseau"]["modes"]["solo"]
    if solo["pool_addr"] != ENDPOINT or not solo.get("pool_wallet"):
        raise RuntimeError("Review pool settings")
    if m["mineur"]["sha256"] != MINER_SHA or m["pack"]["ancre"] != PACK_SHA:
        raise RuntimeError("New release requires review")
    if time.time() < k.ouverture(m):
        raise RuntimeError("Pool not yet open")
    cards = k.slots()
    if not cards or any(k.en_marche(c) for c in cards):
        raise RuntimeError("No selected GPUs or another kit instance running")
    k.choisir_mode("solo")
    if k.mineur_installe()[1] != MINER_SHA:
        _, missing = k.installer_mineur(m, print)
        if missing:
            raise RuntimeError(f"Missing libraries: {missing}")
    if not k.pack_present():
        k.telecharger_pack(m, print)
    k.controler_pack(m)
    for c in cards:
        if not k.essai_valide(c):
            print("Offline GPU check", c["nom"])
            k.essayer(c)
        if not k.essai_valide(c):
            raise RuntimeError("GPU self-test failed")
        k.declarer(c)
    check_pool(k)
    return cards, m


def mine(k, cards, manifest):
    jobs = []
    started = time.time()
    try:
        for c in cards:
            if k.adresse(c) not in k.etat_kit().get("declarees", []):
                raise RuntimeError("Unregistered GPU")
            Path(c["run"]).mkdir(parents=True, exist_ok=True)
            Path(c["stop"]).unlink(missing_ok=True)
            env = k.env_mineur(c, man=manifest)
            if env["TN_POOL_ADDR"] != ENDPOINT or not env.get("TN_NODE_PIN"):
                raise RuntimeError("Unexpected endpoint or missing pin")
            with open(Path(c["run"]) / "hive-solo.log", "w") as log:
                proc = subprocess.Popen(k.commande_mineur(c), cwd=c["run"], env=env,
                                        stdout=log, stderr=subprocess.STDOUT)
            jobs.append((proc, c))
        while True:
            rates = []
            for proc, c in jobs:
                if proc.poll() is not None:
                    raise RuntimeError("Miner exited: " + c["nom"])
                with open(Path(c["run"]) / "hive-solo.log", "rb") as log:
                    log.seek(max(0, os.fstat(log.fileno()).st_size - 32768))
                    matches = k.RE_STATS.findall(log.read().decode(errors="replace"))
                rates.append(float(matches[-1][2]) if matches else 0)
            data = dict(hs=rates, hs_units="hs", algo="vidi", ver="1.0.1",
                        uptime=int(time.time()-started), ar=[0, 0])
            tmp = STATS.with_suffix(".tmp")
            tmp.write_text(json.dumps(data))
            tmp.replace(STATS)
            print("VIDI SOLO units/s", rates)
            time.sleep(15)
    finally:
        for proc, c in jobs:
            if proc.poll() is None:
                Path(c["stop"]).touch()
        for proc, _ in jobs:
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                proc.terminate()
        STATS.unlink(missing_ok=True)


def stop(*_):
    raise SystemExit(0)


if __name__ == "__main__":
    os.umask(0o077)
    kit = load_kit()
    if sys.argv[1:] == ["--check"]:
        try:
            check_pool(kit)
        except (RuntimeError, OSError) as error:
            sys.exit(str(error))
        sys.exit(0)
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, stop)
    with (BASE / "hive-solo.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        mine(kit, *prepare(kit))
