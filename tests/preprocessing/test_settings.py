"""Tests for preprocessing configuration."""

from dataclasses import FrozenInstanceError

import pytest

from flowcast.preprocessing.settings import PreprocessingSettings


def test_default_settings():
    settings = PreprocessingSettings()

    assert settings.reconciliation_policy == "baseline"
    assert settings.timezone == "America/New_York"
    assert settings.threads == 4
    assert settings.memory_limit == "4GB"


def test_custom_settings(tmp_path):
    settings = PreprocessingSettings(
        raw_data_dir=tmp_path / "raw",
        processed_data_dir=tmp_path / "processed",
        temp_dir=tmp_path / "tmp",
        reconciliation_policy="r3",
        memory_limit="2GB",
        threads=2,
    )

    assert settings.raw_data_dir == tmp_path / "raw"
    assert settings.processed_data_dir == tmp_path / "processed"
    assert settings.temp_dir == tmp_path / "tmp"
    assert settings.reconciliation_policy == "r3"
    assert settings.memory_limit == "2GB"
    assert settings.threads == 2


@pytest.mark.parametrize("threads", [0, -1])
def test_invalid_thread_count(threads):
    with pytest.raises(ValueError, match="Thread count"):
        PreprocessingSettings(threads=threads)


def test_empty_memory_limit():
    with pytest.raises(ValueError, match="Memory limit"):
        PreprocessingSettings(memory_limit="")


def test_invalid_reconciliation_policy():
    with pytest.raises(ValueError, match="Unsupported reconciliation policy"):
        PreprocessingSettings(reconciliation_policy="unknown")


def test_settings_are_immutable():
    settings = PreprocessingSettings()

    with pytest.raises(FrozenInstanceError):
        settings.threads = 8
