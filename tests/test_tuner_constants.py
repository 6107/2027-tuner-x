"""Tests for the team-adjusted Tuner X constants and the drivetrain factory."""

import math
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from phoenix6 import swerve
from phoenix6.signals import NeutralModeValue
from wpimath.units import inches_to_meters

import constants
from robot_2027.generated.tuner_constants import TunerConstants


def test_steer_feedback_is_remote_cancoder():
    # FUSED needs a Pro license; REMOTE avoids the CTRE warning
    assert TunerConstants._steer_feedback_type == swerve.SteerFeedbackType.REMOTE_CANCODER


def test_idle_neutral_mode_is_brake():
    assert TunerConstants._drive_initial_configs.motor_output.neutral_mode == NeutralModeValue.BRAKE
    assert TunerConstants._steer_initial_configs.motor_output.neutral_mode == NeutralModeValue.BRAKE


def test_modules_have_unique_can_ids():
    ids = []
    for prefix in ("front_left", "front_right", "back_left", "back_right"):
        ids += [getattr(TunerConstants, f"_{prefix}_{kind}_id") for kind in ("drive_motor", "steer_motor", "encoder")]
    ids.append(TunerConstants._pigeon_id)
    assert len(ids) == len(set(ids))


def test_drive_kinematics_matches_module_positions():
    positions = [
        (TunerConstants._front_left_x_pos, TunerConstants._front_left_y_pos),
        (TunerConstants._front_right_x_pos, TunerConstants._front_right_y_pos),
        (TunerConstants._back_left_x_pos, TunerConstants._back_left_y_pos),
        (TunerConstants._back_right_x_pos, TunerConstants._back_right_y_pos),
    ]
    modules = constants.DriveKinematics.get_modules()
    assert len(modules) == 4
    for module, (x, y) in zip(modules, positions):
        assert module.x == pytest.approx(x)
        assert module.y == pytest.approx(y)


def test_wheel_geometry():
    assert constants.WHEEL_RADIUS == TunerConstants._wheel_radius
    assert constants.WHEEL_DIAMETER == pytest.approx(2 * inches_to_meters(2))
    assert constants.WHEEL_CIRCUMFERENCE == pytest.approx(constants.WHEEL_DIAMETER * math.pi)


def test_max_speed_comes_from_tuner_constants():
    assert constants.MyRobotConstants().MAX_SPEED == TunerConstants.speed_at_12_volts


def test_create_drivetrain_wraps_tuner_subsystem_with_shared_pigeon():
    container = MagicMock()
    tuner_subsystem = MagicMock()
    gyro = MagicMock()

    with (
        patch("robot_2027.subsystems.command_swerve_drivetrain.CommandSwerveDrivetrain",
              return_value=tuner_subsystem) as tuner_cls,
        patch("lib_6107.subsystems.gyro.gyro.Gyro.create", return_value=gyro) as gyro_create,
        patch("lib_6107.subsystems.drivetrain.ctre_drivesubsystem.CtreDriveSubsystem") as drive_cls,
    ):
        result = TunerConstants.create_drivetrain(container)

    # Tuner X drivetrain built from the module constants in FL, FR, BL, BR order
    drivetrain_constants, modules = tuner_cls.call_args.args
    assert drivetrain_constants is TunerConstants.drivetrain_constants
    assert modules == [TunerConstants.front_left, TunerConstants.front_right,
                       TunerConstants.back_left, TunerConstants.back_right]

    # The Tuner X Pigeon is shared with the Gyro wrapper, and the gyro is initialized
    assert gyro_create.call_args.kwargs["inst"] is tuner_subsystem.pigeon2
    assert gyro_create.call_args.kwargs["device_id"] == TunerConstants._pigeon_id
    gyro.initialize.assert_called_once()

    # Wrapped by the lib drive subsystem with CTRE vendor constants
    tuner_arg, consts, container_arg = drive_cls.call_args.args
    assert tuner_arg is tuner_subsystem
    assert container_arg is container
    assert consts.gyro is gyro
    assert consts.VendorConstants.vendor == "CTRE"
    assert result is drive_cls.return_value


def test_create_drivetrain_accepts_drive_constant_overrides():
    with (
        patch("robot_2027.subsystems.command_swerve_drivetrain.CommandSwerveDrivetrain"),
        patch("lib_6107.subsystems.gyro.gyro.Gyro.create"),
        patch("lib_6107.subsystems.drivetrain.ctre_drivesubsystem.CtreDriveSubsystem") as drive_cls,
    ):
        TunerConstants.create_drivetrain(SimpleNamespace(), DriveSlewRate=3)

    assert drive_cls.call_args.args[1].DriveSlewRate == 3
