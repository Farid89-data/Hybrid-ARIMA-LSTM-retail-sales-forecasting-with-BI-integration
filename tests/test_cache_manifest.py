"""POST-AUDIT cache-manifest tests (audit A16 / A34).

The mutation tests change one configuration value (or one data checksum, or one parameter) and check
that the cached result is no longer reused. Everything runs in a temporary folder on a synthetic panel.
"""

import dataclasses
import json

import pytest

from src import cache_manifest, config, experiment
from conftest import synthetic_panel

CHECKSUMS = (
    "# test checksums\n"
    "aaaa1111  m5-forecasting-accuracy/calendar.csv\n"
    "bbbb2222  m5-forecasting-accuracy/sales_train_evaluation.csv\n"
    "cccc3333  rossmann-store-sales/train.csv\n"
)


@pytest.fixture
def checksum_file(tmp_path, monkeypatch):
    path = tmp_path / "checksums.sha256"
    path.write_text(CHECKSUMS, encoding="utf-8")
    monkeypatch.setattr(cache_manifest, "CHECKSUM_FILE", path)
    return path


def test_manifest_is_deterministic_and_dataset_specific(checksum_file):
    a = cache_manifest.build_manifest("m5", "prepare")
    b = cache_manifest.build_manifest("m5", "prepare")
    assert cache_manifest.manifest_hash(a) == cache_manifest.manifest_hash(b)
    assert set(a["data"]) == {"m5-forecasting-accuracy/calendar.csv",
                              "m5-forecasting-accuracy/sales_train_evaluation.csv"}
    assert "rossmann-store-sales/train.csv" not in a["data"]


def test_changing_one_dataset_config_value_changes_the_hash(checksum_file, monkeypatch):
    before = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "prepare"))
    monkeypatch.setitem(config.DATASETS, "m5", dataclasses.replace(config.M5_CONFIG, n_test_origins=13))
    after = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "prepare"))
    assert before != after


def test_changing_one_protocol_constant_changes_the_hash(checksum_file, monkeypatch):
    before = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "statistical"))
    monkeypatch.setattr(config, "HORIZON", 21)
    after = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "statistical"))
    assert before != after


def test_changing_a_data_checksum_changes_the_hash(checksum_file):
    before = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "prepare"))
    checksum_file.write_text(CHECKSUMS.replace("bbbb2222", "dddd4444"), encoding="utf-8")
    after = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "prepare"))
    assert before != after


def test_changing_a_stage_parameter_changes_the_hash(checksum_file):
    a = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "neural", params={"lr": 0.001}))
    b = cache_manifest.manifest_hash(cache_manifest.build_manifest("m5", "neural", params={"lr": 0.01}))
    assert a != b


def test_cache_is_a_miss_after_a_config_change(tmp_path, checksum_file, monkeypatch):
    path = tmp_path / "stage.pkl"
    path.write_bytes(b"result")
    cache_manifest.write_sidecar(path, cache_manifest.build_manifest("m5", "statistical"))
    assert cache_manifest.cache_status(path, cache_manifest.build_manifest("m5", "statistical")) == "hit"
    assert cache_manifest.reusable(path, cache_manifest.build_manifest("m5", "statistical"))
    # Mutation: one config value changes -> the cached file must not be reused.
    monkeypatch.setitem(config.DATASETS, "m5", dataclasses.replace(config.M5_CONFIG, n_test_origins=13))
    changed = cache_manifest.build_manifest("m5", "statistical")
    assert cache_manifest.cache_status(path, changed) == "miss"
    assert not cache_manifest.reusable(path, changed)


def test_legacy_file_without_sidecar_is_reused_but_reported(tmp_path, checksum_file, caplog):
    path = tmp_path / "old_checkpoint.pkl"
    path.write_bytes(b"old")
    manifest = cache_manifest.build_manifest("m5", "statistical")
    assert cache_manifest.cache_status(path, manifest) == "legacy"
    with caplog.at_level("WARNING"):
        assert cache_manifest.reusable(path, manifest)
    assert "no manifest" in caplog.text
    assert "old_checkpoint.pkl" in cache_manifest.legacy_files(tmp_path, patterns=("*.pkl",))


def test_missing_file_is_a_miss(tmp_path, checksum_file):
    manifest = cache_manifest.build_manifest("m5", "prepare")
    assert cache_manifest.cache_status(tmp_path / "absent.pkl", manifest) == "miss"


def test_sidecar_records_the_manifest_hash(tmp_path, checksum_file):
    path = tmp_path / "x.csv.gz"
    path.write_bytes(b"x")
    manifest = cache_manifest.build_manifest("rossmann", "neural", params={"kind": "lstm"})
    digest = cache_manifest.write_sidecar(path, manifest)
    recorded = json.loads(cache_manifest.sidecar_path(path).read_text(encoding="utf-8"))
    assert recorded["manifest_hash"] == digest == cache_manifest.manifest_hash(manifest)


def test_prepare_recomputes_only_when_its_manifest_changes(tmp_path, checksum_file, monkeypatch):
    """End to end: prepare() loads the panel once; a config change forces one more load."""
    monkeypatch.setattr(config, "INTERIM_DIR", tmp_path)
    calls = {"n": 0}

    def fake_loader(name, raw_dir=None):
        calls["n"] += 1
        return synthetic_panel(n_series=2, n_days=1941, seed=0)

    monkeypatch.setattr(experiment.data_loader, "load_panel", fake_loader)
    experiment.prepare("m5")
    assert calls["n"] == 1
    experiment.prepare("m5")  # same manifest: cache hit, no reload
    assert calls["n"] == 1
    monkeypatch.setitem(config.DATASETS, "m5", dataclasses.replace(config.M5_CONFIG, n_test_origins=13))
    experiment.prepare("m5")  # one config value changed: cache miss, recomputed
    assert calls["n"] == 2
