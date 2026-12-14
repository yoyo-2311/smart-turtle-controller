#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from smart_turtle_interface.msg import TurtleCommand # type: ignore


class CommandPublisher(Node):
    def __init__(self):
        super().__init__('command_publisher')
        self.declare_parameter('pattern', 'circle')
        self.declare_parameter('speed', 1.0)
        self.publisher = self.create_publisher(TurtleCommand, '/smart_turtle/command', 10)
        self.timer = self.create_timer(1.0, self.publish_command)

    def publish_command(self):
        pattern = self.get_parameter('pattern').value
        speed = self.get_parameter('speed').value

        message = TurtleCommand()
        message.command = pattern
        message.speed = float(speed)
        self.publisher.publish(message)
        self.get_logger().info(f'Published command: {pattern}, speed: {speed}')


def main(args=None):
    rclpy.init(args=args)
    node = CommandPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
