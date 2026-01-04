#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import Joy
from exomy.msg import RoverCommand
from locomotion_modes import LocomotionMode
import math

# Define locomotion modes
global locomotion_mode
global motors_enabled

locomotion_mode = LocomotionMode.ACKERMANN.value
motors_enabled = True


def callback(data):

    global locomotion_mode
    global motors_enabled

    rover_cmd = RoverCommand()

    # Reading out joystick data
    y = data.axes[1]
    x = data.axes[0]

    # Reading out button data to set locomotion mode
    if data.buttons[0] == 1:   # X
        locomotion_mode = LocomotionMode.POINT_TURN.value
    if data.buttons[1] == 1:   # A
        locomotion_mode = LocomotionMode.ACKERMANN.value
    if data.buttons[3] == 1:   # Y
        locomotion_mode = LocomotionMode.CRABBING.value

    rover_cmd.locomotion_mode = int(locomotion_mode)

    # Enable / disable motors
    if data.buttons[9] == 1:   # START
        motors_enabled = not motors_enabled
        rospy.loginfo(f"Motors enabled: {motors_enabled}")

    rover_cmd.motors_enabled = bool(motors_enabled)

    # Velocity must be an integer
    rover_cmd.vel = int(100 * min(math.sqrt(x*x + y*y), 1.0))

    # Steering must be an integer
    rover_cmd.steering = int(math.atan2(y, x) * 180.0 / math.pi)

    rover_cmd.connected = True

    pub.publish(rover_cmd)


if __name__ == '__main__':
    global pub

    rospy.init_node('joystick_parser_node')
    rospy.loginfo('joystick_parser_node started')

    sub = rospy.Subscriber("/joy", Joy, callback, queue_size=1)
    pub = rospy.Publisher('/rover_command', RoverCommand, queue_size=1)

    rospy.spin()
