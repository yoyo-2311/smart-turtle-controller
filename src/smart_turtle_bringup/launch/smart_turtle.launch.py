#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    parameter_file = os.path.join(
        get_package_share_directory('smart_turtle_bringup'),
        'config',
        'turtle_param.yaml')

    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node'),
        Node(
            package='smart_turtle_py',
            executable='command_publisher',
            parameters=[parameter_file]),
        Node(package='smart_turtle_py', executable='turtle_controller'),
        Node(package='smart_turtle_py', executable='reset_node'),
    ])
