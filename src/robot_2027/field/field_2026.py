# ------------------------------------------------------------------------ #
#      o-o      o                o                                         #
#     /         |                |                                         #
#    O     o  o O-o  o-o o-o     |  oo o--o o-o o-o                        #
#     \    |  | |  | |-' |   \   o | | |  |  /   /                         #
#      o-o o--O o-o  o-o o    o-o  o-o-o--O o-o o-o                        #
#             |                           |                                #
#          o--o                        o--o                                #
#                        o--o      o         o                             #
#                        |   |     |         |  o                          #
#                        O-Oo  o-o O-o  o-o -o-    o-o o-o                 #
#                        |  \  | | |  | | |  |  | |     \                  #
#                        o   o o-o o-o  o-o  o  |  o-o o-o                 #
#                                                                          #
#    Jemison High School - Huntsville Alabama                              #
# ------------------------------------------------------------------------ #
"""
2026 - Rebuilt: the season specific field. (All measurements are in metric units)

YEAR SPECIFIC FILE. Everything in here describes the 2026 game and WILL CHANGE for 2027:

* ``REBUILT_SOURCES``: which field variants exist and where their AprilTag data comes from
* the field/game constants (hub, bumps, start lines, match timing)
* ``RebuiltField``: zones, hub location and the hub 'shift' timing logic

The year independent part (current layout, set/get, change callbacks, alliance, selector) lives in
``lib_6107.field.GameField``. To create the 2027 version copy this file to ``field_2027.py``, replace the sources,
constants and game logic, and pass the 2027 coordinate convention (see ``lib_6107/field/coordinates.py``).

NOTE: We are using the 2026 coordinate system until the 2027 field data is released.
"""

import logging
from enum import IntEnum, auto

from commands2.button import Trigger
from robotpy_fields import FieldId
from wpilib import Alliance, DriverStationBackend, Timer
from wpimath import Pose2d, Pose3d, Rotation3d, Transform3d, Translation2d, Translation3d
from wpimath.units import inches_to_meters, meters, seconds

from lib_6107.field import FieldSource, FlipUtil, GameField

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------------------------------------------
# 2026 game timing

AUTONOMOUS_DURATION: seconds = 20  # Both hubs active

TELEOP_DURATION: seconds = 140
TRANSITION_DURATION: seconds = 10  # Both hubs active
SHIFT_DURATION: seconds = 25  # Total of 4 shifts
END_GAME_DURATION: seconds = 30  # Both hubs active

SHIFT_CHANGE_DELTA_BEFORE: int = 3  # Seconds before a shift change that we start warning
SHIFT_CHANGE_DELTA_AFTER: int = 5  # Seconds after a shift change (window used when going to feed)

# Teleop match times (remaining) are END_GAME + SHIFT_DURATION * i for i in 0..4: 30, 55, 80, 105 and 130 seconds
HUB_CHANGE_COUNT: int = 5

# ---------------------------------------------------------------------------------------------------------------
# 2026 field

FIELD_X_SIZE: meters = 16.54  # Field Length. Used only if no layout could be loaded
FIELD_Y_SIZE: meters = 8.07  # Field Width. Used only if no layout could be loaded

CENTER_LINE: meters = FIELD_X_SIZE / 2  # Divides the neutral zone
MID_FIELD: meters = FIELD_Y_SIZE / 2  # Divides left/right (lengthwise) zone

BLUE_START_LINE = inches_to_meters(182.11 - (47 / 2) - 2)
RED_START_LINE = FIELD_X_SIZE - inches_to_meters(182.11 - (47 / 2) - 2)

BLUE_BUMP_X_CENTER = inches_to_meters(182.11)
RED_BUMP_X_CENTER = FIELD_X_SIZE - inches_to_meters(182.11)

BLUE_HUB_X_OFFSET: meters = inches_to_meters(182.11)
RED_HUB_X_OFFSET: meters = FIELD_X_SIZE - BLUE_HUB_X_OFFSET

# In simulation, the software will not enforce a maximum field
# size, so this needs to be accounted for so the robot stays on
# The field.
#
# The values below do not account the size of the robot

SIM_X_OFFSET_METERS: meters = 0.140
SIM_Y_OFFSET_METERS: meters = 0.95

# TODO: Maybe best to have item below in a different constants file closer to subsystem that supplies it
SHOOTER_LOCATION = Transform3d(  # TODO: Need to confim
    Translation3d(-0.102, 0.178, 0.368),
    Rotation3d(),  # In cad this is the center of the top most plate on the flywheel output (if we had CAD)
)

# The hubs are centered across the width of the field
BLUE_HUB_LOCATION = Translation2d(BLUE_HUB_X_OFFSET, MID_FIELD)
RED_HUB_LOCATION = Translation2d(RED_HUB_X_OFFSET, MID_FIELD)

# ---------------------------------------------------------------------------------------------------------------
# 2026 AprilTag/field sources. The first one is the default (and the first entry of the simulation chooser).
#
# Each source tries (in order) the robotpy_fields library id and then the JSON file under
# deploy/fields/apriltags/. The JSON files are the ones we used at the 2026 regionals.

REBUILT_SOURCES: tuple[FieldSource, ...] = (
    FieldSource(
        key="welded",
        name="Rebuilt (Welded)",
        field_id=FieldId.FRC_2026_REBUILT_WELDED,
        deploy_file="2026-rebuilt-welded.json",
    ),
    FieldSource(
        key="andymark",
        name="Rebuilt (AndyMark)",
        field_id=FieldId.FRC_2026_REBUILT_ANDY_MARK,
        deploy_file="2026-rebuilt-andymark.json",
    ),
)


class FieldLocation(IntEnum):
    ALLIANCE_LEFT = auto()
    ALLIANCE_RIGHT = auto()
    NEUTRAL_LEFT = auto()
    NEUTRAL_RIGHT = auto()
    OPPONENT_LEFT = auto()
    OPPONENT_RIGHT = auto()


def pose3d_from2d(pose: Pose2d) -> Pose3d:
    return Pose3d(pose.x, pose.y, 0, Rotation3d(0, 0, pose.rotation().radians()))


class RebuiltField(GameField):
    """
    The 2026 Rebuilt field. This class supports BLUE/RED alliances.

    When looking at the playing field, the origin is 0,0 (bottom left corner in landscape
    mode) with the Blue team on the left (lowest x-coordinate).  For the three teams in
    an alliance, we also assume Blue 1 is top left, Red 1 is bottom right.

    NOTE: Any positional information will change each year based on the field.

    All values are in meters.

    :param kwargs: Passed on to ``GameField`` (``alliance_provider``, ``enable_selector``, ``deploy_dir``...)
    """

    def __init__(self, **kwargs):
        super().__init__(
            REBUILT_SOURCES,
            default=REBUILT_SOURCES[0].key,
            default_length=FIELD_X_SIZE,
            default_width=FIELD_Y_SIZE,
            **kwargs,
        )
        self._flip_util: FlipUtil = FlipUtil(self)

        # TODO: Need to implement...
        self._field_estimator = None
        self._hub_estimator = None

    @property
    def flip_util(self) -> FlipUtil:
        """Flips poses for the red alliance"""
        return self._flip_util

    @property
    def field_pose(self) -> Pose2d:
        # TODO: The estimator is not implemented yet
        return self._field_estimator.estimatedPose if self._field_estimator is not None else Pose2d()

    @property
    def hub_pose(self) -> Pose2d:
        return self._hub_estimator.estimatedPose if self._hub_estimator is not None else Pose2d()

    @property
    def hub_location(self) -> Translation2d | None:  # TODO: Validate callers handle 'None' case
        """
        Returns the global field-space location of OUR hub as a Translation2d from the origin, based on the
        alliance color. None if the alliance is not known yet.
        """
        match self.alliance:
            case Alliance.RED:
                return RED_HUB_LOCATION

            case Alliance.BLUE:
                return BLUE_HUB_LOCATION

        return None

    @property
    def distance_to_hub(self) -> meters | None:  # TODO: Validate callers handle 'None' case
        """
        Returns the distance from the robot to the hub in meters, based on the hub estimator
        """
        # TODO: Not implemented yet
        # location = self.hub_location
        # if location is not None:
        #     location.distance((pose3d_from2d(self.hub_pose) + SHOOTER_LOCATION)
        #                       .toPose2d().translation())
        # return None
        return 0.0

    #############################################################
    #  Status and Triggers important to the match

    @property
    def autonomous_winner(self) -> Alliance | None:
        """
        Returns the alliance that won autonomous, or None if unknown
        This is determined by the game specific message sent by the field
        https://docs.wpilib.org/en/stable/docs/yearly-overview/2026-game-data.html
        """
        match DriverStationBackend.get_game_data():
            case "R":
                return Alliance.RED

            case "B":
                return Alliance.BLUE

        return None

    @property
    def won_autonomous(self) -> bool | None:  # TODO: Validate callers handle 'None' case
        """
        Returns true if our alliance won autonomous, false otherwise. None if unknown.

        This is not cached since the game data arrives after autonomous ends.
        """
        alliance = self.alliance
        winner = self.autonomous_winner

        if alliance is None or winner is None:
            return None

        return winner == alliance

    @property
    def hub_about_to_change(self) -> bool:
        """
        Returns true during 3 seconds before a hub change, which happens at
        2:10, 1:45, 1:20, 55, and 30 seconds remaining
        """
        time = Timer.get_match_time()
        if time <= 0:
            return False  # safety net for negative time, assume it's not about to change (testing)

        return any(
            END_GAME_DURATION + SHIFT_DURATION * i + SHIFT_CHANGE_DELTA_BEFORE
            >= time
            >= END_GAME_DURATION + SHIFT_DURATION * i
            for i in range(HUB_CHANGE_COUNT)
        )

    # TODO: Maybe have the controllers 'rumble' when we transition
    #       phases of the game.  Maybe small rumble 5 seconds to go
    @property
    def should_go_to_hub(self) -> bool:
        return self.hub_about_to_change is True and self.hub_active is False

    @property
    def should_go_to_feed(self) -> bool:
        time = Timer.get_match_time()
        if time <= 0:
            return False  # safety net for negative time, assume it's not about to change (testing)

        return (
            any(
                END_GAME_DURATION + SHIFT_DURATION * i - SHIFT_CHANGE_DELTA_BEFORE
                >= time
                >= END_GAME_DURATION + SHIFT_DURATION * i - SHIFT_CHANGE_DELTA_AFTER
                for i in range(HUB_CHANGE_COUNT)
            )
            and not self.hub_active
        )

    @property
    def hub_active(self) -> bool:
        """
        Returns true if the active hub is the one we are scoring on.

        The active hub is determined by the match time and whether we won autonomous
        0-20 seconds: Autonomous, both hubs active

        21-110 seconds: Shift periods, only one hub active
            Shift 1 (86-110s): Hub determined by autonomous winner
            Shift 2 (61-85s):  Hub opposite of autonomous winner
            Shift 3 (36-60s):  Hub determined by autonomous winner
            Shift 4 (21-35s):  Hub opposite of autonomous winner

        111-140 seconds: Endgame, both hubs active
        """
        if DriverStationBackend.is_autonomous():
            return True

        # We are in the Teleop period
        #
        # Get the time remaining in current match period (auto or teleop) in seconds. This
        # value counts down towards zero.
        time = Timer.get_match_time()

        # Is the endgame or the Transition Shift?  Both hubs active at that time
        if time <= END_GAME_DURATION or time >= TELEOP_DURATION - TRANSITION_DURATION:
            return True

        # Do not know. Should not really get here in a real game as the Transision Shift
        # period is 10 seconds and the FMS should have figured things out by now.
        won_autonomous = self.won_autonomous
        if won_autonomous is None:
            return False

        # Trim off the end-game-time so comparisons are easy to do
        time -= END_GAME_DURATION

        # Shift 4: Hub that won autonomous has an active hub
        if time <= SHIFT_DURATION:
            return won_autonomous

        time -= SHIFT_DURATION

        # Shift 3: Hub that DID NOT win autonomous has an active hub
        if time <= SHIFT_DURATION:
            return not won_autonomous

        time -= SHIFT_DURATION

        # Shift 2: Hub that won autonomous has an active hub
        if time <= SHIFT_DURATION:
            return won_autonomous

        # Must be shift 1: Hub that DID NOT win autonomous has an active hub
        return not won_autonomous

    @property
    def hub_about_to_change_trigger(self) -> Trigger:
        return Trigger(lambda: self.hub_about_to_change)

    @property
    def should_go_to_hub_trigger(self) -> Trigger:
        return Trigger(lambda: self.should_go_to_hub)

    @property
    def should_go_to_feed_trigger(self) -> Trigger:
        return Trigger(lambda: self.should_go_to_feed)

    @property
    def shift_trigger(self) -> Trigger:
        """
        Returns a trigger that is active when the hub we are scoring on is active
        This is used for command based programming to enable/disable commands based on hub activity
        See https://docs.wpilib.org/en/stable/docs/software/commandbased/binding-commands-to-triggers.html
        """
        return Trigger(lambda: self.hub_active)

    #############################################################
    #  What area (sub-area) of the field are we in
    def location(self, pose: Pose2d) -> FieldLocation | None:
        left = self.in_left_zone_area(pose.y)
        if left is None:
            return None  # Alliance not known

        if self.in_my_alliance_zone(pose.x):
            return FieldLocation.ALLIANCE_LEFT if left else FieldLocation.ALLIANCE_RIGHT

        if self.in_neutral_zone(pose.x):
            return FieldLocation.NEUTRAL_LEFT if left else FieldLocation.NEUTRAL_RIGHT

        if self.in_my_opponents_zone(pose.x):
            return FieldLocation.OPPONENT_LEFT if left else FieldLocation.OPPONENT_RIGHT

        return None

    def in_blue_alliance_zone(self, x: meters) -> bool:
        return x < inches_to_meters(182.11)

    def in_red_alliance_zone(self, x: meters) -> bool:
        return x > self.field_length - inches_to_meters(182.11)

    def in_neutral_zone(self, x: meters) -> bool:
        return inches_to_meters(182.11) < x < self.field_length - inches_to_meters(182.11)

    def in_my_alliance_zone(self, x: meters) -> bool | None:  # TODO: Validate callers handle 'None' case
        match self.alliance:
            case Alliance.RED:
                return self.in_red_alliance_zone(x)

            case Alliance.BLUE:
                return self.in_blue_alliance_zone(x)
        return None

    def in_my_opponents_zone(self, x: meters) -> bool | None:  # TODO: Validate callers handle 'None' case
        match self.alliance:
            case Alliance.RED:
                return self.in_blue_alliance_zone(x)

            case Alliance.BLUE:
                return self.in_red_alliance_zone(x)
        return None

    def in_left_zone_area(self, y: meters) -> bool | None:  # TODO: Validate callers handle 'None' case
        mid_field = self.field_width / 2

        match self.alliance:
            case Alliance.BLUE:
                return mid_field < y <= self.field_width

            case Alliance.RED:
                return 0 <= y <= mid_field

        return None

    def in_right_zone_area(self, y: meters) -> bool | None:  # TODO: Validate callers handle 'None' case
        left_zone = self.in_left_zone_area(y)

        return None if left_zone is None else not left_zone
