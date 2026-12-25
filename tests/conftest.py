"""Gemeinsames: Importpfad und die Mini-Instanzen „Haus“ und „Haus mit Querstrebe“, an denen von Hand nachgerechnet wird.

Stationen: Quadrat 0-1-2-3, Dach 4 an 2 und 3; die Querstrebe ist die Strecke 1-3."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from frw_netz import haus  # noqa: E402


@pytest.fixture
def haus_ohne():
    """Von Hand (Schritte 0, 1, 2): 5, 12, 2 Stellungen, 6 offen; abgebaut wird nur das Dach."""
    return haus(False)


@pytest.fixture
def haus_mit():
    """Von Hand: 5, 14, 6 Stellungen, keine offen; der Jäger auf Station 3 fängt in einer Runde."""
    return haus(True)
