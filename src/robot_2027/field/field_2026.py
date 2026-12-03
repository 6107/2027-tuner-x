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

NOTE: We are using the 2027 coordinate system.
"""

import logging

from lib_6107.field import FieldSource, GameField
from lib_6107.field.coordinates import FlipUtil
from robotpy_fields import FieldId
from wpimath import Pose2d
from wpimath.units import inches_to_meters, meters

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------------------------------------------
# 2026 field converted to 2027 coordinates (since we do not have a real 2027 field available yet).
# Starting in the 2027 FRC season, the default field coordinate system uses a Center/Red
# origin—placing (0, 0) at the center of the field with the +X axis pointing away from the
# red alliance wall.

FIELD_X_SIZE: meters = 16.54        # Field Length. Used only if no layout could be loaded
FIELD_Y_SIZE: meters = 8.07         # Field Width. Used only if no layout could be loaded

FIELD_CENTER_LINE_X: meters = 0     # Divides the neutral zone

FIELD_MIN_X = -FIELD_X_SIZE / 2
FIELD_MAX_X = FIELD_X_SIZE / 2

FIELD_MIN_Y = -FIELD_Y_SIZE / 2
FIELD_MAX_Y = FIELD_Y_SIZE / 2

# Note, robot only has to overlap the start line, not be centered on it
RED_START_LINE  = FIELD_MIN_X + inches_to_meters(156.61)      # 2027 conversions applied
BLUE_START_LINE = FIELD_MAX_X - inches_to_meters(156.61)      # 2027 conversions applied

# ---------------------------------------------------------------------------------------------------------------
# 2027 AprilTag/field sources. The first one is the default (and the first entry of the simulation chooser).
#
# Each source tries (in order) the robotpy_fields library id and then the JSON file under
# deploy/fields/apriltags/. The JSON files are the ones we used at the 2026 regionals.

REBUILT_SOURCES: tuple[FieldSource, ...] = (
    FieldSource(
        key="welded",
        name="Rebuilt (Welded)",
        field_id=FieldId.FRC_2026_REBUILT_WELDED,
        deploy_file="2027-rebuilt-welded.json",
    ),
    FieldSource(
        key="andymark",
        name="Rebuilt (AndyMark)",
        field_id=FieldId.FRC_2026_REBUILT_ANDY_MARK,
        deploy_file="2027-rebuilt-andymark.json",
    ),
)

class RebuiltField(GameField):
    """
    The 2027 'Rebuilt' field. This class supports BLUE/RED alliances and is in the 2027 coordinate system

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

        # TODO: Need to implement...???
        self._field_estimator = None

    @property
    def flip_util(self) -> FlipUtil:
        """Flips pases (if needed) """
        return self._flip_util

    @property
    def field_pose(self) -> Pose2d:
        # TODO: The estimator is not implemented yet
        return self._field_estimator.estimatedPose if self._field_estimator is not None else Pose2d()
