from __future__ import annotations

import importlib.metadata

import flet as ft
import pytest


def test_upstream_interstitial_class_shape_matches_flet_ads_tag():
    try:
        version = importlib.metadata.version("flet-ads")
    except importlib.metadata.PackageNotFoundError:
        pytest.skip("flet-ads is not installed; run scripts/test_python_matrix.sh")
    import flet_ads

    cls = flet_ads.InterstitialAd
    parts = tuple(int(piece) for piece in version.split(".")[:3])
    if parts < (0, 82, 0):
        assert issubclass(cls, ft.Control)
        assert not issubclass(cls, ft.Service)
    else:
        assert issubclass(cls, ft.Service)
