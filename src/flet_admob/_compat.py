"""Small API shims for the Flet 0.80–1.0 Python control APIs."""
from dataclasses import dataclass

import flet as ft


# Flet 0.80–0.85 represented value objects as dataclasses and did not expose
# the newer ft.value decorator. Keep the same dataclass-based value semantics.
if not hasattr(ft, "value"):
    ft.value = dataclass
