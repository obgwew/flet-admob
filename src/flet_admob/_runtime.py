"""Runtime compatibility checks for flet-admob."""
from __future__ import annotations

import importlib.metadata
import importlib.util
import re
import warnings

_MIN = (0, 80, 0)
_MAX = (0, 86, 5)
_CHECKED = False
_VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:[.+-].*)?$")


def _parse(value: str, package: str) -> tuple[int, int, int]:
    match = _VERSION_RE.fullmatch(value.strip())
    if not match:
        raise RuntimeError(
            f"flet-admob: could not parse version {package}={value}. "
            "Install a supported version between 0.80.0 and 0.86.5."
        )
    return tuple(map(int, match.groups()))


def check_runtime_versions(*, force: bool = False) -> None:
    """Check readable distribution versions once; missing metadata warns only."""
    global _CHECKED
    if _CHECKED and not force:
        return

    found: dict[str, str] = {}
    for distribution, module in (("flet", "flet"), ("flet-ads", "flet_ads")):
        try:
            version = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            if importlib.util.find_spec(module) is None:
                if distribution == "flet":
                    raise ImportError(
                        "flet-admob: flet was not found. Install flet and flet-ads "
                        "with the same version, between 0.80.0 and 0.86.5."
                    )
                raise ImportError(
                    "flet-admob: flet-ads was not found. Install the flet-ads "
                    "version that matches flet (0.80.0 to 0.86.5)."
                )
            warnings.warn(
                "flet-admob: warning: could not read the version metadata of "
                f"{distribution} (.dist-info). Continuing without the runtime "
                "check; flet and flet-ads must have the same version, "
                "between 0.80.0 and 0.86.5.",
                RuntimeWarning,
                stacklevel=2,
            )
            continue

        parsed = _parse(version, distribution)
        if not (_MIN <= parsed <= _MAX):
            raise RuntimeError(
                f"flet-admob: {distribution}={version} is outside the supported "
                "range 0.80.0 to 0.86.5. Install matching supported versions."
            )
        found[distribution] = version

    if "flet" in found and "flet-ads" in found:
        if found["flet"] != found["flet-ads"]:
            raise RuntimeError(
                "flet-admob: version mismatch: "
                f"flet={found['flet']}, flet-ads={found['flet-ads']}. "
                "Both versions must be identical."
            )
    _CHECKED = True
