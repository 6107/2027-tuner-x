#!/usr/bin/env python3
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

import gc
import logging

from lib_6107.robot import Robot

from constants import MyRobotConstants
from robot_2027.field.field_2026 import RebuiltField as MyGameField
from robotcontainer import MyRobotContainer
from sim_physics import PhysicsEngine

# Setup Logging
logger = logging.getLogger(__name__)

"""
The VM is configured to automatically run this class, and to call the functions corresponding to
each mode, as described in the TimedRobot documentation. If you change the name of this class or
the package after creating this project, you must also update the build.gradle file in the
project.
"""
class MyRobot(Robot):
    """
    Our default robot class

    Command v2 robots are encouraged to inherit from TimedCommandRobot, which
    has an implementation of robotPeriodic which runs the scheduler for you
    """
    def __init__(self) -> None:
        # Freeze current GC objects out of collection. This should include most module level
        # objects created. This lowers the number of objects to iterate when looking to run
        # a collection.
        gc.freeze()

        # Initialize our base class. Eventually creates a 'LoggedRobot' with CommandScheduler
        # support
        super().__init__("2027",
                         MyGameField(),
                         robot_constants=MyRobotConstants())
        # TODO: Clean all this out
        # self._replay = HootReplay("./logs/example.hoot")
        print("TODO: Clean all of this out")
        # self._autonomous_command: commands2.Command | None = None
        # # Instantiate our RobotContainer.  This will perform all our button bindings, and put our
        # # autonomous chooser on the Elastic.
        # self._container = RobotContainer()
        #
        # # log and replay timestamp and Driver Station data
        # self._time_and_ds_replay = (
        #     HootAutoReplay()
        #     .with_timestamp_replay()
        #     .with_driver_station_replay()
        #     .with_joystick_replay()
        # )
        # self.add_periodic(self._time_and_ds_replay.update, self.DEFAULT_PERIOD, -0.001)

    def robot_init(self) -> None:
        """
        This function is run when the robot is first started up and should be used for any
        initialization code. For 2026, the base class method handles pretty much
        everything we need. The main exception is what our Robot Container is that sets
        up and centralizes all of our subsystems and mechanism
        """
        super().robot_init(MyRobotContainer.create)

    def end_competition(self) -> None:
        """
        This function is called at the end of competition to clean up and exit. The
        base class once again handles all we need this year.
        """
        # NOTE: If anything year specific needs to be done, do it here before calling
        #       the base class
        pass

        # That's All Folks...
        super().end_competition()

    def robot_periodic(self) -> None:
        # TODO: Nothing here yet, call base class.  Remove this if not needed
        super().robot_periodic()

    def simulation_init(self) -> None:
        """
        Called once, in simulation only, after robot_init. Use our team PhysicsEngine subclass.
        The base class Robot.simulation_periodic drives self._sim.update_sim() each period.
        """
        self._sim = PhysicsEngine(self)

    def disabled_init(self) -> None:
        # Wrap 'init' call in a try/except to catch any unhandled exceptions.
        try:
            super().disabled_init()

        except Exception as _e:
            logger.exception("Unhandled exception during 'disabled_init'")

    def disabled_exit(self) -> None:
        # Wrap 'exit' call in a try/except to catch any unhandled exceptions.
        try:
            super().disabled_exit()

        except Exception as _e:
            logger.exception("Unhandled exception during 'disabled_exit'")

    def autonomous_init(self) -> None:
            # Wrap 'init' call in a try/except to catch any unhandled exceptions.
        try:
            super().autonomous_init()

        except Exception as _e:
            logger.exception("Unhandled exception during 'autonomous_init'")

        # # This autonomous runs the autonomous command selected by your RobotContainer class.
        # self._autonomous_command = self._container.get_autonomous_command()
        #
        # if self._autonomous_command:
        #     commands2.CommandScheduler.get_instance().schedule(self._autonomous_command)

    def autonomous_exit(self) -> None:
        # Wrap 'exit' call in a try/except to catch any unhandled exceptions.
        try:
            super().disabled_exit()

        except Exception as _e:
            logger.exception("Unhandled exception during 'autonomous_exit'")

    def teleop_init(self) -> None:
        # Wrap 'init' call in a try/except to catch any unhandled exceptions.
        try:
            super().teleop_init()

        except Exception as _e:
            logger.exception("Unhandled exception during 'teleop_init'")

        # # This makes sure that the autonomous stops running when
        # # teleop starts running. If you want the autonomous to
        # # continue until interrupted by another command, remove
        # # this line or comment it out.
        # if self._autonomous_command:
        #     commands2.CommandScheduler.get_instance().cancel(self._autonomous_command)

    def teleop_exit(self) -> None:
        # Wrap 'exit' call in a try/except to catch any unhandled exceptions.
        try:
            super().teleop_exit()

        except Exception as _e:
            logger.exception("Unhandled exception during 'teleop_exit'")
