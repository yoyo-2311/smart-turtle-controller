#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    bringup_share_directory = get_package_share_directory('smart_turtle_bringup')
    base_launch_file = os.path.join(
        bringup_share_directory, 'launch', 'smart_turtle.launch.py')

    return LaunchDescription([
        IncludeLaunchDescription(PythonLaunchDescriptionSource(base_launch_file)),
        Node(package='smart_turtle_gui', executable='gui_node'),
    ])
