"""Smoke test: lib_6107's tunables-backed choosers work from the tuner-x project."""

import pytest
from unittest.mock import patch
from tunables import MockTunableBackend, TunableRegistry

from lib_6107.pykit.networktables.loggeddashboardchooser import LoggedDashboardChooser


@pytest.fixture
def backend():
    TunableRegistry.reset()
    mock = MockTunableBackend()
    TunableRegistry.register_backend("", mock)
    yield mock
    TunableRegistry.reset()


def test_chooser_selection_round_trip(backend):
    with patch("lib_6107.pykit.networktables.loggeddashboardchooser.Logger") as logger:
        logger.is_replay.return_value = False
        chooser = LoggedDashboardChooser[str]("Autonomous")
        chooser.add_option("Do Nothing", "nothing")
        chooser.add_option("Leave", "leave")
        chooser.set_default_option("Do Nothing", "nothing")
        chooser.periodic()
        assert chooser.get_selected() == "nothing"

        backend.set_string("/Autonomous/selected", "Leave")
        TunableRegistry.update()
        chooser.periodic()
        assert chooser.get_selected() == "leave"
