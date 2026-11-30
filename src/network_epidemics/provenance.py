"""Record code, configuration, environment, and output hashes for cached studies."""

import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
from datetime import datetime, timezone


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    return {p.name: digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))}


def write_manifest(directory, config, elapsed):
    directory = Path(directory)
    files = {p.relative_to(directory).as_posix(): digest(p)
             for p in sorted(directory.rglob("*")) if p.is_file() and p.name != "manifest.json"}
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": elapsed, "python": platform.python_version(),
        "platform": platform.platform(),
        "dependencies": {name: metadata.version(name) for name in
                         ("numpy", "pandas", "networkx", "matplotlib")},
        "config": config.to_dict(), "source_sha256": source_hashes(),
        "files_sha256": files,
    }
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def verify_results(directory, config=None):
    """Reject stale or edited caches instead of silently mixing experiments."""
    directory = Path(directory)
    path = directory / "manifest.json"
    if not path.exists():
        raise ValueError(f"No manifest found in {directory}; run the study first")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if config is not None and config.to_dict() != manifest["config"]:
        raise ValueError("Cached configuration differs; choose a fresh output directory")
    if source_hashes() != manifest["source_sha256"]:
        raise ValueError("Source code changed; rerun the study with --force")
    for name, expected in manifest["files_sha256"].items():
        p = (directory / name).resolve()
        if not p.is_relative_to(directory.resolve()) or not p.is_file() or digest(p) != expected:
            raise ValueError(f"Missing or changed output: {name}; rerun with --force")
    return manifest
