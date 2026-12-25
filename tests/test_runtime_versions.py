from __future__ import annotations

import importlib.metadata
import importlib.util

import pytest

from flet_admob import _runtime


def _fake_metadata(monkeypatch, versions):
    def version(distribution):
        value = versions.get(distribution)
        if isinstance(value, Exception):
            raise value
        if value is None:
            raise importlib.metadata.PackageNotFoundError(distribution)
        return value

    monkeypatch.setattr(importlib.metadata, "version", version)
    monkeypatch.setattr(importlib.util, "find_spec", lambda _module: object())


def test_matching_readable_versions_are_accepted(monkeypatch):
    _fake_metadata(monkeypatch, {"flet": "0.80.0", "flet-ads": "0.80.0"})
    _runtime.check_runtime_versions(force=True)


def test_missing_dist_info_warns_and_continues_when_modules_exist(monkeypatch):
    _fake_metadata(
        monkeypatch,
        {
            "flet": importlib.metadata.PackageNotFoundError("flet"),
            "flet-ads": "0.86.5",
        },
    )
    with pytest.warns(RuntimeWarning, match=r"flet \(\.dist-info\)"):
        _runtime.check_runtime_versions(force=True)


def test_readable_version_outside_supported_range_is_rejected(monkeypatch):
    _fake_metadata(monkeypatch, {"flet": "1.0.0", "flet-ads": "1.0.0"})
    with pytest.raises(RuntimeError, match="خارج النطاق المدعوم"):
        _runtime.check_runtime_versions(force=True)


def test_readable_version_mismatch_is_rejected(monkeypatch):
    _fake_metadata(monkeypatch, {"flet": "0.80.0", "flet-ads": "0.81.0"})
    with pytest.raises(RuntimeError, match="عدم تطابق الإصدارات"):
        _runtime.check_runtime_versions(force=True)


def test_missing_importable_package_is_rejected(monkeypatch):
    _fake_metadata(monkeypatch, {"flet": None, "flet-ads": "0.80.0"})
    monkeypatch.setattr(importlib.util, "find_spec", lambda module: None if module == "flet" else object())
    with pytest.raises(ImportError, match="لم يتم العثور على flet"):
        _runtime.check_runtime_versions(force=True)
