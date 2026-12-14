#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_srvs.srv import Empty


class ResetNode(Node):
    def __init__(self):
        super().__init__('reset_node')
        self.reset_client = self.create_client(Empty, '/reset')
        self.clear_client = self.create_client(Empty, '/clear')

        self.get_logger().info('Waiting for /reset and /clear services...')
        while not self.reset_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/reset service not available, waiting again...')
        while not self.clear_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/clear service not available, waiting again...')

        self.timer = self.create_timer(10.0, self.reset_and_clear)

    def reset_and_clear(self):
        reset_future = self.reset_client.call_async(Empty.Request())
        clear_future = self.clear_client.call_async(Empty.Request())
        reset_future.add_done_callback(lambda future: self.log_result(future, '/reset'))
        clear_future.add_done_callback(lambda future: self.log_result(future, '/clear'))

    def log_result(self, future, service_name):
        try:
            future.result()
            self.get_logger().info(f'{service_name} call succeeded.')
        except Exception as error:
            self.get_logger().error(f'{service_name} call failed: {error}')


def main(args=None):
    rclpy.init(args=args)
    node = ResetNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
