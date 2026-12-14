#!/usr/bin/env python3

import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose

from smart_turtle_interface.msg import TurtleCommand


class TurtleController(Node):
    def __init__(self):
        super().__init__('turtle_controller')
        self.subscription = self.create_subscription(
            TurtleCommand, '/smart_turtle/command', self.command_callback, 10)
        self.pose_subscription = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer = self.create_timer(0.02, self.control_loop)

        self.pattern = None
        self.speed = 0.0
        self.square_phase = 'straight'
        self.square_sides_completed = 0
        self.square_phase_start = self.get_clock().now()
        self.current_theta = None
        self.theta_at_rotation_start = None
        self.spiral_start = self.get_clock().now()
        self.warned_unknown_patterns = set()

    def command_callback(self, message):
        pattern_changed = message.command != self.pattern
        self.pattern = message.command
        self.speed = message.speed

        if pattern_changed:
            now = self.get_clock().now()
            if self.pattern == 'square':
                self.reset_square(now)
            elif self.pattern == 'spiral':
                self.spiral_start = now

    def reset_square(self, now):
        self.square_phase = 'straight'
        self.square_sides_completed = 0
        self.square_phase_start = now
        self.theta_at_rotation_start = None

    def pose_callback(self, message):
        self.current_theta = message.theta

    def control_loop(self):
        twist = Twist()
        if self.pattern is None:
            self.publisher.publish(twist)
            return

        pattern = self.pattern
        if pattern == 'circle':
            twist.linear.x = self.speed
            twist.angular.z = self.speed * 0.5
        elif pattern == 'square':
            twist = self.square_twist()
        elif pattern == 'spiral':
            twist = self.spiral_twist()
        else:
            if pattern not in self.warned_unknown_patterns:
                self.get_logger().warning(
                    f"Unknown pattern '{pattern}'; using circle behavior.")
                self.warned_unknown_patterns.add(pattern)
            twist.linear.x = self.speed
            twist.angular.z = self.speed * 0.5

        self.publisher.publish(twist)

    def square_twist(self):
        twist = Twist()
        now = self.get_clock().now()
        elapsed = (now - self.square_phase_start).nanoseconds / 1e9

        if self.speed <= 0.0:
            self.get_logger().warning('Square pattern needs a positive speed; publishing zero velocity.')
            return twist

        SIDE_LENGTH = 3.0
        straight_duration = SIDE_LENGTH / self.speed
        if self.square_phase == 'straight':
            if elapsed >= straight_duration:
                if self.current_theta is None:
                    return twist
                self.square_phase = 'rotate'
                self.square_phase_start = now
                self.theta_at_rotation_start = self.current_theta
            else:
                twist.linear.x = self.speed
                return twist

        if self.theta_at_rotation_start is not None and self.current_theta is not None:
            turned_angle = (
                (self.current_theta - self.theta_at_rotation_start + math.pi)
                % (2.0 * math.pi)
                - math.pi)
        else:
            turned_angle = 0.0

        if turned_angle >= math.pi / 2.0:
            self.square_sides_completed = (self.square_sides_completed + 1) % 4
            self.square_phase = 'straight'
            self.square_phase_start = now
            self.theta_at_rotation_start = None
        else:
            twist.angular.z = self.speed
        return twist

    def spiral_twist(self):
        twist = Twist()
        now = self.get_clock().now()
        elapsed = (now - self.spiral_start).nanoseconds / 1e9
        twist.linear.x = self.speed
        twist.angular.z = max(0.05, self.speed / (1.0 + 0.1 * elapsed))
        return twist


def main(args=None):
    rclpy.init(args=args)
    node = TurtleController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
