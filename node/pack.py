"""Build an allowlisted HiveOS release. Never archive the working tree."""
from pathlib import Path
import tarfile

root = Path(__file__).resolve().parent
with tarfile.open(root.parent.parent / "vidinode-1.1.0.tar.gz", "w:gz") as archive:
    for filename in ("h-config.sh", "h-manifest.conf", "h-run.sh", "h-stats.sh", "solo.py"):
        path = root / filename
        if path.is_symlink() or b"\r" in path.read_bytes():
            raise ValueError(filename)
        info = tarfile.TarInfo("vidinode/" + filename)
        info.mode = 0o755 if filename.endswith(".sh") else 0o644
        info.size = path.stat().st_size
        with path.open("rb") as stream:
            archive.addfile(info, stream)
