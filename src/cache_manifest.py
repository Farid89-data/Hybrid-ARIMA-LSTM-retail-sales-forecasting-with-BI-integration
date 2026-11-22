"""Manifest-based cache validity (POST-AUDIT, audit A16 / A34).

A cached result is reused only when its manifest matches the current one. A manifest is a canonical
JSON record of everything the cached stage depends on:

* ``data``: SHA-256 checksums of the raw Kaggle files for the dataset (``data/checksums.sha256``);
* ``config``: dataset settings (:class:`src.config.DatasetConfig`) and the protocol constants;
* ``params``: stage parameters (for example the tuned hyperparameters of a network);
* ``code``: SHA-256 of the source modules that compute the stage (not of the whole repository, so an
  unrelated edit such as to a dashboard export does not invalidate expensive forecasts);
* ``stage`` and ``schema``: the stage name and the manifest version.

Each cache file ``<file>`` gets a sidecar ``<file>.manifest.json`` written when it is created. On reading:

* ``"hit"``: the sidecar hash equals the current hash, so the file is reused;
* ``"miss"``: the sidecar hash differs, so the file must be recomputed (never reused);
* ``"legacy"``: no sidecar. Files made before this change are reused with a warning, because
  re-running them would retrain models. They are NOT verified. See the changelog for the list.

Only the cache mechanism is changed. Outputs, the frozen test set and the protocol are not.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import logging
from pathlib import Path

from . import config

LOGGER = logging.getLogger(__name__)
SCHEMA = 1
CHECKSUM_FILE = config.CODE_DIR / "data" / "checksums.sha256"
SRC_DIR = config.CODE_DIR / "src"
# Source modules that determine each stage's output. Edits to other modules do not change the key.
STAGE_MODULES = {
    "prepare": ["config.py", "data_loader.py", "preprocessing.py"],
    "statistical": ["config.py", "data_loader.py", "preprocessing.py", "experiment.py",
                    "statistical_models.py", "utils.py"],
    "neural": ["config.py", "data_loader.py", "preprocessing.py", "experiment.py",
               "feature_engineering.py", "hybrid_model.py", "neural_networks.py", "utils.py"],
}
PROTOCOL_CONSTANTS = ("HORIZON", "SEASONAL_PERIOD", "N_VALIDATION_ORIGINS", "PI_LEVEL", "SEEDS",
                      "PRIMARY_SEED", "ANOMALY_FRACTION", "ANOMALY_WINDOW")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def data_checksums(dataset: str, checksum_file: Path | None = None) -> dict:
    """Checksums of the raw files of one dataset, read from the repository's checksum file.

    A name that is not a registered dataset (used only by unit tests) has no raw files: empty dict.
    """
    if dataset not in config.DATASETS:
        return {}
    path = checksum_file or CHECKSUM_FILE
    subdir = config.DATASETS[dataset].raw_subdir
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        if rel.strip().startswith(subdir + "/"):
            out[rel.strip()] = digest
    if not out:
        raise ValueError(f"no checksums for {dataset} in {path}")
    return dict(sorted(out.items()))


def config_snapshot(dataset: str) -> dict:
    """Dataset settings and protocol constants that the cached stages depend on."""
    cfg = config.DATASETS.get(dataset)
    return {
        "dataset": dataclasses.asdict(cfg) if cfg is not None else {"name": dataset, "registered": False},
        "protocol": {name: getattr(config, name) for name in PROTOCOL_CONSTANTS},
    }


def code_hash(stage: str) -> str:
    """Hash of the source modules listed for the stage (contents, in a fixed order)."""
    parts = []
    for name in STAGE_MODULES[stage]:
        parts.append(name.encode() + b"\0" + (SRC_DIR / name).read_bytes())
    return _sha256_bytes(b"\0".join(parts))


def build_manifest(dataset: str, stage: str, params: dict | None = None,
                   checksum_file: Path | None = None) -> dict:
    if stage not in STAGE_MODULES:
        raise ValueError(f"unknown stage: {stage}")
    return {
        "schema": SCHEMA,
        "stage": stage,
        "dataset": dataset,
        "data": data_checksums(dataset, checksum_file),
        "config": config_snapshot(dataset),
        "params": params or {},
        "code": code_hash(stage),
    }


def manifest_hash(manifest: dict) -> str:
    """SHA-256 of the canonical JSON form of a manifest."""
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), default=str)
    return _sha256_bytes(canonical.encode("utf-8"))


def sidecar_path(path: Path) -> Path:
    return path.with_name(path.name + ".manifest.json")


def write_sidecar(path: Path, manifest: dict) -> str:
    """Record the manifest that produced ``path``. Returns the manifest hash."""
    digest = manifest_hash(manifest)
    payload = {"manifest_hash": digest, "manifest": manifest}
    sidecar_path(path).write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
    return digest


def cache_status(path: Path, manifest: dict) -> str:
    """``"hit"``, ``"miss"`` or ``"legacy"`` (see the module docstring). A missing data file is a miss."""
    if not path.exists():
        return "miss"
    side = sidecar_path(path)
    if not side.exists():
        return "legacy"
    recorded = json.loads(side.read_text(encoding="utf-8")).get("manifest_hash")
    return "hit" if recorded == manifest_hash(manifest) else "miss"


def reusable(path: Path, manifest: dict) -> bool:
    """True when the cache file may be loaded. Legacy files are loaded with a logged warning."""
    status = cache_status(path, manifest)
    if status == "legacy":
        LOGGER.warning("cache %s has no manifest (made before the POST-AUDIT change); reused unverified", path.name)
        return True
    if status == "miss":
        LOGGER.info("cache %s does not match the current manifest; recomputing", path.name)
    return status == "hit"


def legacy_files(directory: Path, patterns=("*.pkl", "*.csv.gz", "*.npz")) -> list[str]:
    """Cache-like files in a directory with no sidecar (for the QA report)."""
    found = []
    for pattern in patterns:
        for p in sorted(directory.glob(pattern)):
            if not sidecar_path(p).exists():
                found.append(p.name)
    return found
