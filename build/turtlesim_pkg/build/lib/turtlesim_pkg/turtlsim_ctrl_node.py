"""Publish velocity commands for the first turtle in turtlesim."""

import rclpy
from geometry_msgs.msg import Twist
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class TurtlesimCtrlNode(Node):
    """Drive the turtle in a circle with a periodic velocity command."""

    def __init__(self):
        super().__init__('turtlsim_ctrl_node')
        self.velocity_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.publish_velocity)

    def publish_velocity(self):
        """Send forward and angular velocity to the turtle."""
        command = Twist()
        command.linear.x = 1.0
        command.angular.z = 1.0
        self.velocity_publisher.publish(command)


def main(args=None):
    """Run the turtle controller until shutdown."""
    rclpy.init(args=args)
    node = TurtlesimCtrlNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
