#
# Copyright (c) FIRST and other WPILib contributors.
# Open Source Software; you can modify and/or share it under the terms of
# the WPILib BSD license file in the root directory of this project.
#
import logging

import commands2

from commands2 import Subsystem
from commands2 import cmd
from commands2.button import CommandXboxController, Trigger
from commands2.sysid import SysIdRoutine
from phoenix6 import swerve
from wpilib import RobotState
from wpimath import ChassisVelocities, Rotation2d
from wpimath.units import rotations_to_radians

from lib_6107.robotcontainer import RobotContainer

from robot_2027.field.field_2026 import RebuiltField
from robot_2027.generated.tuner_constants import TunerConstants
from swerve_telemetry import SwerveTelemetry

logger = logging.getLogger(__name__)


class MyRobotContainer(RobotContainer):
    """
    This class is where the bulk of the robot should be declared. Since Command-based is a
    "declarative" paradigm, very little robot logic should actually be handled in the :class:`.Robot`
    periodic methods (other than the scheduler calls). Instead, the structure of the robot (including
    subsystems, commands, and button mappings) should be declared here.
    """

    def __init__(self, robot: 'MyRobot') -> None:
        # The robot's subsystems
        ##########################################
        #  Subsystems (fully initialized in base class when it calls into
        #  the subsystem_init() function.  First declare everything that we will create
        #  later in the subsystem_init() function
        #
        self.robot_drive = None

        # Now let the base class handle most of the rest of the work
        super().__init__(robot)

        ##########################################
        #   ALERTS, overwrite it with ours (which are derived from the base alerts
        #
        print("TODO: Add in alert support")  # TODO: Should this be part of logging init?
        # self._alerts: MyRobotAlerts = MyRobotAlerts(self) TODO: Add in later

        ########################################################
        # Configure the button bindings
        for controller, port_id in self._controllers:
            if isinstance(controller, CommandXboxController):
                self.configure_button_bindings_xbox(controller, port_id)

            elif controller is not None:
                logger.error(f"Unsupported controller type {type(controller)}")

        # Configure the additional autos that do not come from
        print("TODO: Add a couple of autos once path planner libraries available")
        # self.configure_additional_autos()   # TODO: Add in later

        # Speed limiter useful during initial development
        self._limit_chooser = None
        self.configure_speed_limiter()

        ########################################################
        # Initialize the Elastic for each subsystem
        # Elastic setup
        # for subsystem in self.subsystems:
        #     if hasattr(subsystem, "dashboard_initialize") and callable(getattr(subsystem,
        #                                                                        "dashboard_initialize")):
        #         subsystem.dashboard_initialize()

        print("Several TODOs in robotcontainer.py are not yet implemented.  See comments in the code for details.")


        ##################################
        # Original Tuner-x code below

        # self._max_speed = (1.0 * TunerConstants.speed_at_12_volts)  # speed_at_12_volts desired top speed
        # self._max_angular_rate = rotations_to_radians(0.75)  # 3/4 of a rotation per second max angular velocity
        #
        # # Setting up bindings for necessary control of the swerve drive platform
        # self._drive = (
        #     swerve.requests.FieldCentric()
        #     .with_drive_request_type(
        #         swerve.SwerveModule.DriveRequestType.OPEN_LOOP_VOLTAGE
        #     )  # Use open-loop control for drive motors
        # )
        # self._auto_drive = (
        #     swerve.requests.ApplyFieldVelocity()
        #     .with_forward_perspective(
        #         swerve.requests.ForwardPerspectiveValue.OPERATOR_PERSPECTIVE
        #     )
        #     .with_drive_request_type(
        #         swerve.SwerveModule.DriveRequestType.OPEN_LOOP_VOLTAGE
        #     )
        # )
        # self._brake = swerve.requests.SwerveDriveBrake()
        # self._point = swerve.requests.PointWheelsAt()
        #
        # self._logger = SwerveTelemetry(self._max_speed)
        #
        # self._joystick = CommandXboxController(0)
        #
        # self.drivetrain = TunerConstants.create_drivetrain()
        #
        # # Configure the button bindings
        # self.configure_button_bindings()

    @staticmethod
    def create(robot: 'Robot') -> RobotContainer:
        """
        This is passed into the base 'Robot' class's robotInit to be initialized
        near the end of that initialization section.
        """
        return MyRobotContainer(robot)

    def subsystem_init(self) -> tuple[Subsystem, ...]:
        """
        Create all subsystems for this years robot
        """
        subsystems: list[Subsystem] = []

        ##########################################
        #  Drivetrain
        #
        self.robot_drive = TunerConstants.create_drivetrain(self)
        subsystems.append(self.robot_drive)

        # ##########################################
        # #   VISION
        # #
        # camera_subsystems = self._init_vision_subsystems()
        # subsystems.extend(camera_subsystems)

        # ##########################################
        # # Mechanism simulation (MUST BE THE LAST SUBSYSTEM INITIALIZED)
        # if self.simulation:
        #     self._mechanism_2d = RobotMech(self)
        #     subsystems.append(self._mechanism_2d)

        return tuple(subsystems)


    # def _init_vision_subsystems(self) -> tuple[Subsystem, ...]:
    #     camera_subsystems = []
    #     # TODO: Do we need to prioritize the cameras so some cameras get serviced first in a multi-vision robot
    #     for camera_info in (FRONT_CAMERA_INFO, REAR_CAMERA_INFO, RIGHT_CAMERA_INFO, LEFT_CAMERA_INFO):
    #
    #         camera_subsystem = VisionSubsystem.create(camera_info, self.robot_drive,
    #                                                   self.game_field)
    #         if camera_subsystem is not None:
    #             camera_subsystems.append(camera_subsystem)
    #             self._cameras[camera_info["Label"]] = camera_subsystem
    #
    #     return tuple(camera_subsystems)


    def _configure_driver_button_bindings_xbox(self, controller: CommandXboxController) -> None:
        """
        Use this method to define your button->command mappings. Buttons can be created by
        instantiating a :GenericHID or one of its subclasses (Joystick or XboxController),
        and then passing it to a JoystickButton.

        """
        x_limiter = self.robot_drive.x_drive_limiter
        y_limiter = self.robot_drive.y_drive_limiter
        turn_limiter = self.robot_drive.turn_limiter

        self.robot_drive.setDefaultCommand(
            # Drivetrain will execute this command periodically. The slew rate limiters are
            # applied to both the drive and turn aspects of the command.
            self.robot_drive.apply_request(
                lambda: (
                    self.robot_drive.drive_request.with_velocity_x(
                        x_limiter.calculate(-self._driver_controller.get_left_y() * self.max_speed))
                    .with_velocity_y(y_limiter.calculate(-self._driver_controller.get_left_x() * self.max_speed))
                    .with_rotational_rate(
                        turn_limiter.calculate(-self._driver_controller.get_right_x() * self.max_angular_rate))
                )
            )
        )
        # Idle while the robot is disabled. This ensures the configured
        # neutral mode is applied to the drive motors while disabled.
        idle = swerve.requests.Idle()

        Trigger(DriverStation.isDisabled).whileTrue(
            self.robot_drive.apply_request(lambda: idle).ignoringDisable(True)
        )
        # # Left Trigger - Rotate (in-place) toward best AprilTag.
        # if self.camera("front") is not None:
        #     def turn_to_object():
        #         x = self.camera("front").x_offset
        #         print(f"x={x}")
        #         turn_speed = -0.005 * x
        #         self.robot_drive.rotate(turn_speed)
        #
        #     controller.left_trigger(threshold=0.25).whileTrue(RunCommand(turn_to_object,
        #                                                                 self.robot_drive))
        #     controller.left_trigger(threshold=0.25).onFalse(InstantCommand(lambda: self.robot_drive.stop()))

        # Right Trigger - Follow the best AprilTag around the room

        # Left Bumper - Reset the default drive to field-centric
        controller.left_bumper().on_true(InstantCommand(lambda: self.robot_drive.set_field_centric_drive(True)))

        # Left Bumper - Reset the default drive to robot-centric
        controller.right_bumper().on_true(InstantCommand(lambda: self.robot_drive.set_field_centric_drive(False)))

        # A Button - Brake
        controller.a().while_true(
            self.robot_drive.apply_request(lambda: self.robot_drive.brake_request)
        )
        # B Button -

        # Y Button - Reset Telemetry
        # controller.y().onTrue(TODO COMMAND(self.robot_drive, x=1.0, y=4.0, heading=0))
        controller.y().on_true(PrintCommand("Y BUTTON PRESS = TODO"))

        # Start Button
        # TODO -> add support : controller.start().onTrue(cmd.runOnce(lambda: self.robot_drive.resetGyroToInitial))



    def configure_button_bindings(self) -> None:
        """
        Use this method to define your button->command mappings. Buttons can be created by
        instantiating a :GenericHID or one of its subclasses (Joystick or XboxController),
        and then passing it to a JoystickButton.
        """

        # Note that X is defined as forward according to WPILib convention,
        # and Y is defined as to the left according to WPILib convention.
        self.drivetrain.set_default_command(
            # Drivetrain will execute this command periodically
            self.drivetrain.apply_request(
                lambda: (
                    self._drive.with_velocity_x(
                        -self._joystick.get_left_y() * self._max_speed
                    )  # Drive forward with negative Y (forward)
                    .with_velocity_y(
                        -self._joystick.get_left_x() * self._max_speed
                    )  # Drive left with negative X (left)
                    .with_rotational_rate(
                        -self._joystick.get_right_x() * self._max_angular_rate
                    )  # Drive counterclockwise with negative X (left)
                )
            )
        )

        # Idle while the robot is disabled. This ensures the configured
        # neutral mode is applied to the drive motors while disabled.
        idle = swerve.requests.Idle()
        Trigger(RobotState.is_disabled).while_true(
            self.drivetrain.apply_request(lambda: idle).ignoring_disable(True)
        )

        self._joystick.a().while_true(self.drivetrain.apply_request(lambda: self._brake))
        self._joystick.b().while_true(
            self.drivetrain.apply_request(
                lambda: self._point.with_module_direction(
                    Rotation2d(-self._joystick.get_left_y(), -self._joystick.get_left_x())
                )
            )
        )

        # Run SysId routines when holding back (view)/start (menu) and X/Y.
        # Note that each routine should be run exactly once in a single log.
        (self._joystick.view() & self._joystick.y()).while_true(
            self.drivetrain.sys_id_dynamic(SysIdRoutine.Direction.FORWARD)
        )
        (self._joystick.view() & self._joystick.x()).while_true(
            self.drivetrain.sys_id_dynamic(SysIdRoutine.Direction.REVERSE)
        )
        (self._joystick.menu() & self._joystick.y()).while_true(
            self.drivetrain.sys_id_quasistatic(SysIdRoutine.Direction.FORWARD)
        )
        (self._joystick.menu() & self._joystick.x()).while_true(
            self.drivetrain.sys_id_quasistatic(SysIdRoutine.Direction.REVERSE)
        )

        # reset the field-centric heading on left bumper press
        self._joystick.left_bumper().on_true(
            self.drivetrain.run_once(self.drivetrain.seed_field_centric)
        )

        self.drivetrain.register_telemetry(
            lambda state: self._logger.telemeterize(state)
        )

    def get_autonomous_command(self) -> commands2.Command:
        """
        Use this to pass the autonomous command to the main {@link Robot} class.

        :returns: the command to run in autonomous
        """
        # Simple drive forward auton
        idle = swerve.requests.Idle()
        return cmd.sequence(
            # Reset our field centric heading to match the robot
            # facing away from our alliance station wall (0 deg).
            self.drivetrain.run_once(
                lambda: self.drivetrain.seed_field_centric(Rotation2d.from_degrees(0))
            ),
            # Then slowly drive forward (away from us) for 2 seconds.
            self.drivetrain.apply_request(
                lambda: (
                    self._auto_drive.with_velocity(
                        ChassisVelocities(1.0, 0.0, 0.0)
                    )
                )
            )
            .with_timeout(2.0),
            # Finally idle for the rest of auton
            self.drivetrain.apply_request(lambda: idle)
        )
