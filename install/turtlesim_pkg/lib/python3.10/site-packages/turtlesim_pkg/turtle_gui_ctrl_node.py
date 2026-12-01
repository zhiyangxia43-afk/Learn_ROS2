"""Control a turtlesim turtle from a PyQt window."""

from functools import partial
from math import degrees

from geometry_msgs.msg import Twist
from PyQt5.QtCore import QEvent, QTimer
from PyQt5.QtWidgets import (
    QApplication, QDoubleSpinBox, QFormLayout, QGridLayout, QGroupBox,
    QLabel, QPushButton, QVBoxLayout, QWidget,
)
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class TurtleGuiCtrlNode(Node):
    """Publish velocity commands and receive the turtle's latest pose."""

    def __init__(self):
        super().__init__('turtle_gui_ctrl_node')
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.latest_pose = None
        self.create_subscription(Pose, '/turtle1/pose', self.receive_pose, 1)

    def receive_pose(self, pose):
        """Keep the most recent simulator feedback for the next GUI refresh."""
        self.latest_pose = pose

    def publish_velocity(self, linear, angular):
        """Send a forward speed and a turning speed to the turtle."""
        command = Twist()
        command.linear.x = linear
        command.angular.z = angular
        self.publisher.publish(command)


class ControlWindow(QWidget):
    """Drive the turtle while a direction button is held."""

    def __init__(self, node):
        super().__init__()
        self.node = node
        self.direction = (0, 0)
        self.setWindowTitle('小乌龟控制台')

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('按住方向按钮移动，松开即停。'))
        speeds = QFormLayout()
        self.linear_speed = QDoubleSpinBox()
        self.angular_speed = QDoubleSpinBox()
        for label, field, unit in (
            ('目标线速度', self.linear_speed, ' m/s'),
            ('目标角速度', self.angular_speed, ' rad/s'),
        ):
            field.setRange(0.0, 10.0)
            field.setSingleStep(0.1)
            field.setValue(1.0)
            field.setSuffix(unit)
            speeds.addRow(label, field)
        layout.addLayout(speeds)

        pad = QGridLayout()
        for label, row, column, linear, angular in (
            ('前进', 0, 1, 1, 0),
            ('左转', 1, 0, 0, 1),
            ('右转', 1, 2, 0, -1),
            ('后退', 2, 1, -1, 0),
        ):
            button = QPushButton(label)
            button.pressed.connect(partial(self.set_direction, linear, angular))
            button.released.connect(self.stop)
            pad.addWidget(button, row, column)
        stop_button = QPushButton('停止')
        stop_button.pressed.connect(self.stop)
        pad.addWidget(stop_button, 1, 1)
        layout.addLayout(pad)

        feedback = QGroupBox('实时状态 · /turtle1/pose')
        fields = QFormLayout(feedback)
        self.x_value = QLabel('—')
        self.y_value = QLabel('—')
        self.heading_value = QLabel('—')
        self.linear_value = QLabel('—')
        self.angular_value = QLabel('—')
        fields.addRow('X 坐标', self.x_value)
        fields.addRow('Y 坐标', self.y_value)
        fields.addRow('Z 坐标', QLabel('0.00 m（二维平面）'))
        fields.addRow('朝向角 θ', self.heading_value)
        fields.addRow('实际线速度', self.linear_value)
        fields.addRow('实际角速度', self.angular_value)
        layout.addWidget(feedback)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(100)

    def set_direction(self, linear, angular):
        """Set the direction and send the first command immediately."""
        self.direction = (linear, angular)
        self.publish_direction()

    def publish_direction(self):
        """Apply the selected speeds to the active direction."""
        linear, angular = self.direction
        if rclpy.ok():
            self.node.publish_velocity(
                linear * self.linear_speed.value(), angular * self.angular_speed.value())

    def stop(self):
        """Clear the active direction and send a zero velocity command."""
        self.set_direction(0, 0)

    def tick(self):
        """Service ROS events and refresh velocity while a button is held."""
        if not rclpy.ok():
            QApplication.quit()
            return
        rclpy.spin_once(self.node, timeout_sec=0)
        pose = self.node.latest_pose
        if pose is not None:
            self.x_value.setText(f'{pose.x:.2f} m')
            self.y_value.setText(f'{pose.y:.2f} m')
            self.heading_value.setText(f'{degrees(pose.theta):.1f}°（{pose.theta:.3f} rad）')
            self.linear_value.setText(f'{pose.linear_velocity:.2f} m/s')
            self.angular_value.setText(f'{pose.angular_velocity:.2f} rad/s')
        if self.direction != (0, 0):
            self.publish_direction()

    def changeEvent(self, event):
        """Stop on focus loss, even if the button release goes to another window."""
        if event.type() == QEvent.ActivationChange and not self.isActiveWindow():
            if self.direction != (0, 0):
                self.stop()
        super().changeEvent(event)


def main(args=None):
    """Run the PyQt event loop and release ROS resources on exit."""
    rclpy.init(args=args)
    node = TurtleGuiCtrlNode()
    try:
        app = QApplication([])
        window = ControlWindow(node)
        app.aboutToQuit.connect(window.stop)
        window.show()
        app.exec_()
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
