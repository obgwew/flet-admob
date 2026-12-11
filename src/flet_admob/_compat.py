"""Support for Flet releases that predate ``ft.value``."""

from dataclasses import dataclass

import flet as ft

value = getattr(ft, "value", dataclass)
