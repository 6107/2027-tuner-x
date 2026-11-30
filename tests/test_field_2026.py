"""Tests for the 2027 (Rebuilt) year-specific field built on lib_6107.field.GameField"""

from pathlib import Path
from unittest.mock import patch

import pytest
from commands2.button import Trigger
from wpilib import Alliance
from wpimath import Pose2d, Rotation2d

from lib_6107.field import FieldChange, FieldLayout
from robot_2027.field import field_2026
from robot_2027.field.field_2026 import FIELD_X_SIZE, FieldLocation, RebuiltField

DEPLOY_DIR = Path(__file__).resolve().parent.parent / "src" / "deploy"


def make_field(alliance: Alliance | None = Alliance.BLUE) -> RebuiltField:
    return RebuiltField(alliance_provider=lambda: alliance, enable_selector=False, deploy_dir=DEPLOY_DIR)


class TestSources:
    def test_welded_is_default_with_32_tags(self):
        field = make_field()
        assert field.source.key == "welded"
        assert len(field.layout.tags) == 32
        assert field.field_length == pytest.approx(16.541, abs=0.01)

    def test_switch_to_andymark_notifies(self):
        field = make_field()
        changes: list[FieldChange] = []
        field.register_callback(changes.append)

        assert field.set_field("andymark") is True
        assert len(changes) == 1
        assert changes[0].source.key == "andymark"
        assert field.field_length == pytest.approx(16.518, abs=0.01)

    def test_unknown_field_raises(self):
        with pytest.raises(KeyError):
            make_field().set_field("nope")

    def test_deploy_json_matches_library_data(self):
        for key, name in (("welded", "2027-rebuilt-welded.json"), ("andymark", "2027-rebuilt-andymark.json")):
            field = make_field()
            field.set_field(key)
            legacy = FieldLayout.from_json(DEPLOY_DIR / "fields" / "apriltags" / name)
            assert set(legacy.tags) == set(field.layout.tags)
            assert legacy.length == pytest.approx(field.field_length, abs=0.01)

    def test_tag_pose_lookup(self):
        field = make_field()
        pose = field.get_tag_pose(1)
        assert pose is not None
        assert field.get_tag_pose(9999) is None


@pytest.mark.skip(reason="Feature is currently deprecated")
class TestHubLocation:
    def test_hub_is_centered_across_the_width(self):
        assert field_2026.BLUE_HUB_LOCATION.y == pytest.approx(field_2026.FIELD_Y_SIZE / 2)
        assert field_2026.RED_HUB_LOCATION.y == pytest.approx(field_2026.FIELD_Y_SIZE / 2)

    def test_hub_location_follows_alliance(self):
        assert make_field(Alliance.BLUE).hub_location == field_2026.BLUE_HUB_LOCATION
        assert make_field(Alliance.RED).hub_location == field_2026.RED_HUB_LOCATION
        assert make_field(None).hub_location is None

@pytest.mark.skip(reason="Feature is currently deprecated")
class TestZones:
    def test_x_zones(self):
        field = make_field()
        assert field.in_blue_alliance_zone(1.0)
        assert not field.in_blue_alliance_zone(8.0)
        assert field.in_neutral_zone(8.0)
        assert field.in_red_alliance_zone(FIELD_X_SIZE - 1.0)

    @pytest.mark.parametrize(
        "alliance, x, y, expected",
        [
            (Alliance.BLUE, 1.0, 6.0, FieldLocation.ALLIANCE_LEFT),
            (Alliance.BLUE, 1.0, 2.0, FieldLocation.ALLIANCE_RIGHT),
            (Alliance.BLUE, 8.0, 6.0, FieldLocation.NEUTRAL_LEFT),
            (Alliance.BLUE, 8.0, 2.0, FieldLocation.NEUTRAL_RIGHT),
            (Alliance.BLUE, 15.0, 6.0, FieldLocation.OPPONENT_LEFT),
            (Alliance.BLUE, 15.0, 2.0, FieldLocation.OPPONENT_RIGHT),
            (Alliance.RED, 15.0, 2.0, FieldLocation.ALLIANCE_LEFT),
            (Alliance.RED, 15.0, 6.0, FieldLocation.ALLIANCE_RIGHT),
            (Alliance.RED, 1.0, 2.0, FieldLocation.OPPONENT_LEFT),
        ],
    )
    def test_location(self, alliance, x, y, expected):
        assert make_field(alliance).location(Pose2d(x, y, Rotation2d())) == expected

    def test_unknown_alliance(self):
        field = make_field(None)
        assert field.location(Pose2d(1.0, 1.0, Rotation2d())) is None
        assert field.in_my_alliance_zone(1.0) is None
        assert field.in_left_zone_area(1.0) is None
        assert field.in_right_zone_area(1.0) is None


def timeline(alliance: Alliance | None, winner: str | None, match_time: float, auto: bool = False):
    """Patch the driver station / timer so hub logic sees the requested moment of the match"""
    field = make_field(alliance)
    patches = (
        patch.object(field_2026, "DriverStationBackend"),
        patch.object(field_2026, "Timer"),
    )
    ds = patches[0].start()
    timer = patches[1].start()
    ds.get_game_data.return_value = winner
    ds.is_autonomous.return_value = auto
    timer.get_match_time.return_value = match_time
    return field, patches


@pytest.fixture(autouse=True)
def _stop_patches():
    yield
    patch.stopall()


@pytest.mark.skip(reason="Feature is currently deprecated")
class TestHubTimeline:
    def test_autonomous_winner_parsing(self):
        for winner, expected in (("R", Alliance.RED), ("B", Alliance.BLUE), ("", None), (None, None)):
            field, _ = timeline(Alliance.BLUE, winner, 100)
            assert field.autonomous_winner == expected
            patch.stopall()

    def test_won_autonomous_unknown(self):
        field, _ = timeline(Alliance.BLUE, None, 100)
        assert field.won_autonomous is None

    def test_won_autonomous_is_live(self):
        field, _ = timeline(Alliance.BLUE, None, 100)
        assert field.won_autonomous is None
        field_2026.DriverStationBackend.get_game_data.return_value = "B"
        assert field.won_autonomous is True

    def test_active_during_auto(self):
        field, _ = timeline(Alliance.BLUE, None, 15, auto=True)
        assert field.hub_active is True

    @pytest.mark.parametrize("time", [135, 130, 30, 10])
    def test_both_active_transition_and_endgame(self, time):
        field, _ = timeline(Alliance.BLUE, "R", time)
        assert field.hub_active is True

    def test_inactive_if_winner_unknown(self):
        field, _ = timeline(Alliance.BLUE, None, 100)
        assert field.hub_active is False

    @pytest.mark.parametrize(
        "time, active_when_we_won",
        [(120, False), (95, True), (70, False), (45, True)],  # shifts 1, 2, 3, 4
    )
    def test_shifts(self, time, active_when_we_won):
        won, _ = timeline(Alliance.BLUE, "B", time)
        assert won.hub_active is active_when_we_won
        patch.stopall()

        lost, _ = timeline(Alliance.BLUE, "R", time)
        assert lost.hub_active is (not active_when_we_won)

    def test_about_to_change(self):
        field, _ = timeline(Alliance.BLUE, "B", 56)
        assert field.hub_about_to_change is True
        field_2026.Timer.get_match_time.return_value = 70
        assert field.hub_about_to_change is False
        field_2026.Timer.get_match_time.return_value = -1
        assert field.hub_about_to_change is False

    def test_triggers_are_real_triggers(self):
        field, _ = timeline(Alliance.BLUE, "B", 100)
        for trigger in (
            field.shift_trigger,
            field.hub_about_to_change_trigger,
            field.should_go_to_hub_trigger,
            field.should_go_to_feed_trigger,
        ):
            assert isinstance(trigger, Trigger)

    def test_shift_trigger_tracks_hub_active(self):
        field, _ = timeline(Alliance.BLUE, "R", 95)
        trigger = field.shift_trigger
        assert trigger() is False  # shift 2 (80-105s left), we lost autonomous -> our hub is inactive
        field_2026.Timer.get_match_time.return_value = 70  # shift 3 flips it
        assert trigger() is True
