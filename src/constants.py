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
#
# Constants for source in this subdirectory will go here

import math
from dataclasses import dataclass
from enum import IntEnum, unique

from lib_6107.constants import NetworkConstants, RobotConstants, SimulationConstants
from lib_6107.subsystems.constants import VisionSubsystemType
from wpimath import Rotation3d, SwerveDrive4Kinematics, Transform3d, Translation2d, Translation3d, Pose2d, Rotation2d
from wpimath.units import (
    degrees_to_radians,
    inches_to_meters,
    kilograms,
    lbs_to_kilograms,
    meters,
    meters_per_second,
    radians_per_second,
    rotations_to_radians,
    seconds,
)

from robot_2027.generated.tuner_constants import TunerConstants  # Use Tuner X constants if available

@dataclass(slots=True)
class MyRobotConstants(RobotConstants):
    """
    Update for fields unique to the 2026-Rebuilt robot
    """
    ROBOT_MASS: kilograms = lbs_to_kilograms(60)

    ROBOT_CHASSIS_X_WIDTH: meters = inches_to_meters(27)
    ROBOT_CHASSIS_Y_WIDTH: meters = inches_to_meters(27)

    ###########################
    # Robot periodic rate
    # ROBOT_PERIOD: seconds = 0.020

    SCHEDULER_OFFSET: seconds = 0.02
    """Commands V2 scheduler slot offset after periodic"""

    ###########################
    # Drivetrain  (often overridden in real-robot based on Tuner-X constants)
    MAX_SPEED: meters_per_second = TunerConstants.speed_at_12_volts
    MAX_ANGULAR_VELOCITY: radians_per_second = rotations_to_radians(0.75)  # TODO: Measure this

    ###########################
    # Additional 2026 game constants
    AUTONOMOUS_END_TRIGGER_TIME = 10  # Autonomous End Game Timing

WHEEL_RADIUS: meters = TunerConstants._wheel_radius
WHEEL_DIAMETER: meters = WHEEL_RADIUS * 2
WHEEL_CIRCUMFERENCE: meters = WHEEL_DIAMETER * math.pi

DriveKinematics = SwerveDrive4Kinematics(
    Translation2d(TunerConstants._front_left_x_pos, TunerConstants._front_left_y_pos),
    Translation2d(TunerConstants._front_right_x_pos, TunerConstants._front_right_y_pos),
    Translation2d(TunerConstants._back_left_x_pos, TunerConstants._back_left_y_pos),
    Translation2d(TunerConstants._back_right_x_pos, TunerConstants._back_right_y_pos)
)

#################################################################
# Other subsystem and device constants for this year's project

@unique
class DeviceID(IntEnum):
    REV_POWER_DISTRIBUTION_HUB = 1

    # Drivetrain and IMU is provided already via Tuner X
    DRIVETRAIN_LEFT_FRONT_TURNING_ID = TunerConstants._front_left_steer_motor_id
    DRIVETRAIN_LEFT_FRONT_DRIVING_ID = TunerConstants._front_left_drive_motor_id
    DRIVETRAIN_LEFT_FRONT_ENCODER_ID = TunerConstants._front_left_encoder_id

    DRIVETRAIN_RIGHT_FRONT_TURNING_ID = TunerConstants._front_right_steer_motor_id
    DRIVETRAIN_RIGHT_FRONT_DRIVING_ID = TunerConstants._front_right_drive_motor_id
    DRIVETRAIN_RIGHT_FRONT_ENCODER_ID = TunerConstants._front_right_encoder_id

    DRIVETRAIN_LEFT_REAR_TURNING_ID = TunerConstants._back_left_steer_motor_id
    DRIVETRAIN_LEFT_REAR_DRIVING_ID = TunerConstants._back_left_drive_motor_id
    DRIVETRAIN_LEFT_REAR_ENCODER_ID = TunerConstants._back_left_encoder_id

    DRIVETRAIN_RIGHT_REAR_TURNING_ID = TunerConstants._back_right_steer_motor_id
    DRIVETRAIN_RIGHT_REAR_DRIVING_ID = TunerConstants._back_right_drive_motor_id
    DRIVETRAIN_RIGHT_REAR_ENCODER_ID = TunerConstants._back_right_encoder_id

    GYRO_DEVICE_ID = TunerConstants._pigeon_id

#################################################################################
# IP Address Assignments.  Not used in code, but kept here for recording purposes
#                          and are the 'At Home' assigned values
@dataclass(slots=True)
class MyNetworkConstants(NetworkConstants):

    RADIO_2_MAC_ADDRESS = "48:DA:35:B0:B1:E0"  # Not used, but helps us tell them apart since we have two available
    RADIO_2_WIFI_PWD = "NameNumber"

    # Following are for recording purposes only. Also not used..
    # PHOTONVISION_STATIC = f"10.{super().TEAM}.11"
    # LIMELIGHT_STATIC = f"10.{super().TEAM}.12"
    # LIMELIGHT_ALT_STATIC = f"10.{super().TEAM}.13"
    #
    # # mDNS (DNS names are case-insensitive)
    # TEAM_LAPTOP_MDMS = f"{super().TEAM}-frc.local"
    #
    # PHOTON_VISION_NAME = "pf-6107-frc"
    # PHOTONVISION_MDMS = f"{PHOTON_VISION_NAME}.local"
    # LIMELIGHT_MDMS = "limelight.local"  # TODO: Make unique, add team #
    # LIMELIGHT_ALT_MDMS = "limelight-alt.local"  # TODO: Make unique, add team #

@dataclass(slots=True)
class MySimulationConstants(SimulationConstants):
    """Simulation configuration and starting positions for robot.

    Defines robot starting poses for each alliance and location during
    simulation and test matches. Poses include position (x, y) and rotation,
    matching FRC field geometry for accuracy.

    Default poses are calibrated for the 2026-Rebuilt field but can be
    overridden for future years' fields.

    The starting line coordinates are measured from the blue alliance side:
    - BLUE_START_LINE: Starting X coordinate for blue alliance
    - RED_START_LINE: Starting X coordinate for red alliance (mirrored)

    Attributes:
        BLUE_START_LINE (meters): X coordinate of blue alliance starting line.
            Calculated from 2026 field: 182.11 inches − 47 inches (robot) ÷ 2 − 2 inches.
        RED_START_LINE (meters): X coordinate of red alliance starting line.
            Mirror of BLUE_START_LINE across field centerline (16.54 m field width).
        BLUE_TEST_POSE (Dict[int, Pose2d]): Starting poses for blue alliance
            by location (1=left, 2=center, 3=right). Each pose includes position
            and rotation. Blue alliance poses face field (rotation π).
        RED_TEST_POSE (Dict[int, Pose2d]): Starting poses for red alliance
            by location (1=left, 2=center, 3=right). Red alliance poses face
            opposite direction (rotation 0).
    """

    # TODO: These are field constants and also year specific.  Find a better way to support
    #       them while also providing a default (or an exception) if they are not initialized
    #
    # TODO: Since we are focusing on 2027 as our first official release, make sure we
    #       update the coordinate system to the new 2027 system. Mainly need to be aligned with
    #       the april tag coordinates we are working with.
    #
    from robot_2027.field.field_2026 import BLUE_START_LINE as BLUE_START_LINE_2026
    from robot_2027.field.field_2026 import RED_START_LINE as RED_START_LINE_2026

    BLUE_START_LINE: meters = BLUE_START_LINE_2026
    """X coordinate of blue alliance starting line in meters."""

    RED_START_LINE: meters = RED_START_LINE_2026
    """X coordinate of red alliance starting line in meters (field-mirrored)."""

    BLUE_TEST_POSE = {
        1: Pose2d(BLUE_START_LINE + inches_to_meters(10), inches_to_meters(-75), 0),
        2: Pose2d(BLUE_START_LINE + inches_to_meters(10), 0, 0),
        3: Pose2d(BLUE_START_LINE + inches_to_meters(10), inches_to_meters(-75), 0),
    }
    """Blue alliance starting poses by location (1=left, 2=center, 3=right)."""

    RED_TEST_POSE = {
        1: Pose2d(RED_START_LINE - inches_to_meters(10), inches_to_meters(75), Rotation2d(math.pi)),
        2: Pose2d(RED_START_LINE - inches_to_meters(10), 0, Rotation2d(math.pi)),
        3: Pose2d(RED_START_LINE - inches_to_meters(10), inches_to_meters(-75), Rotation2d(math.pi)),
    }
    """Red alliance starting poses by location (1=left, 2=center, 3=right)."""

#################################################################################
# Camera configurations     TODO: Move this to subsystems

FRONT_CAMERA_INFO = {
    "Type"     : VisionSubsystemType.NONE,   # CAMERA_TYPE_PHOTONVISION,
    "Label"    : "front",
    "Name"     : "PhotonVision",
    "Transform": Transform3d(Translation3d(x=inches_to_meters(-11.0),
                                           y=inches_to_meters(4.25),
                                           z=inches_to_meters(13.625)),
                             Rotation3d(degrees_to_radians(0.0),  # Roll  -  front/back x-axis rotation
                                        degrees_to_radians(-3.0),  # Pitch -  side/side y-axis rotation
                                        degrees_to_radians(0.0))),# Yaw   - left(+) / right(-) z-axis
    "Localizer": False,
    "Trust"    : 1.0  # [0.0..1.0] More trusted cameras are closer to 1.0
}

# TODO: Transform into a re-usable class
REAR_CAMERA_INFO = {
    "Type"     : VisionSubsystemType.NONE, # CameraTypes.CAMERA_TYPE_LIMELIGHT,
    "Label"    : "rear",
    "Name"     : "LimeLight",
    "Transform": Transform3d(Translation3d(x=inches_to_meters(2.5),
                                           y=inches_to_meters(-10.5),
                                           z=inches_to_meters(31.625)),
                             Rotation3d(0.0, 0.0, degrees_to_radians(180.0))),
    "Localizer": False,
    "Trust"    : 1.0  # [0.0..1.0] More trusted cameras are closer to 1.0
}

LEFT_CAMERA_INFO = {
    "Type"     : VisionSubsystemType.NONE,
    "Label"    : "left",
    "Name"     : "",
    "Transform": Transform3d(Translation3d(x=inches_to_meters(0),
                                           y=inches_to_meters(0),
                                           z=inches_to_meters(0)),
                             Rotation3d(0.0, 0.0, degrees_to_radians(90.0))),
    "Localizer": False,
    "Trust"    : 1.0  # [0.0..1.0] More trusted cameras are closer to 1.0
}

RIGHT_CAMERA_INFO = {
    "Type"     : VisionSubsystemType.NONE,
    "Label"    : "right",
    "Name"     : "",
    "Transform": Transform3d(Translation3d(x=inches_to_meters(0),
                                           y=inches_to_meters(0),
                                           z=inches_to_meters(0)),
                             Rotation3d(0.0, 0.0, degrees_to_radians(270.0))),
    "Localizer": False,
    "Trust"    : 1.0  # [0.0..1.0] More trusted cameras are closer to 1.0
}

#################################################################################
# OPENTelemetry Support

# OTEL_SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", default="cyberjagzz")
# OTEL_TRACE_EXPORTER = os.getenv("OTEL_TRACE_EXPORTER", default="console,otlp")
# OTEL_METRICS_EXPORTER = os.getenv("OTEL_METRICS_EXPORTER", default="console")
# OTEL_OLTP_ENDPOINT = os.getenv("OTEL_OLTP_ENDPOINT", default="supermicro:4317")
