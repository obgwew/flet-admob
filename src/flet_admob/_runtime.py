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
            f"flet-admob: تعذر تحليل إصدار {package}={value}. "
            "ثبّت إصداراً صالحاً ضمن 0.80.0–0.86.5."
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
                        "flet-admob: لم يتم العثور على flet. ثبّت flet وflet-ads "
                        "بالإصدار نفسه بين 0.80.0 و0.86.5."
                    )
                raise ImportError(
                    "flet-admob: لم يتم العثور على flet-ads. ثبّت flet-ads "
                    "بالإصدار نفسه المثبت لـ flet (0.80.0–0.86.5)."
                )
            warnings.warn(
                "flet-admob: تحذير: تعذر قراءة بيانات إصدار "
                f"{distribution} (.dist-info). سيتابع التطبيق دون فحص وقت التشغيل؛ "
                "يجب أن تكون flet وflet-ads مثبتتين بإصدار متطابق ضمن "
                "0.80.0–0.86.5.",
                RuntimeWarning,
                stacklevel=2,
            )
            continue

        parsed = _parse(version, distribution)
        if not (_MIN <= parsed <= _MAX):
            raise RuntimeError(
                f"flet-admob: إصدار {distribution}={version} خارج النطاق المدعوم "
                "0.80.0–0.86.5. ثبّت Flet وflet-ads بإصدار مدعوم متطابق."
            )
        found[distribution] = version

    if "flet" in found and "flet-ads" in found:
        if found["flet"] != found["flet-ads"]:
            raise RuntimeError(
                "flet-admob: عدم تطابق الإصدارات: "
                f"flet={found['flet']}, flet-ads={found['flet-ads']}. "
                "يجب أن يتطابق الإصداران تماماً."
            )
    _CHECKED = True
