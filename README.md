# Smart Turtle Controller

A ROS 2 Jazzy project that controls Turtlesim with configurable circle, square and spiral patterns. The project uses a custom message, ROS parameters, topics and services. An optional PyQt5 interface provides desktop controls.

## Packages

- `smart_turtle_interface`: the `TurtleCommand` message (`command` and `speed`).
- `smart_turtle_py`: command publisher, motion controller and periodic reset nodes.
- `smart_turtle_bringup`: configuration and launch files.
- `smart_turtle_gui`: optional PyQt5 desktop interface.

The publisher sends `/smart_turtle/command`; the controller converts commands to `/turtle1/cmd_vel` and uses `/turtle1/pose` for square turns. The reset node calls `/reset` and `/clear` every 10 seconds. The GUI changes the publisher's parameters through ROS services.

## Requirements

- ROS 2 Jazzy with Turtlesim and colcon
- PyQt5 (`python3-pyqt5`) for the optional GUI

## Build and run

From the workspace root:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch smart_turtle_bringup smart_turtle.launch.py
```

For the GUI, replace the final command with:

```bash
ros2 launch smart_turtle_bringup smart_turtle_with_gui.launch.py
```

The default pattern and speed are in `src/smart_turtle_bringup/config/turtle_param.yaml`. To change them while the system is running, source the workspace in another terminal and run, for example:

```bash
ros2 param set /command_publisher pattern square
ros2 param set /command_publisher speed 2.0
```

See [PROJECT_REPORT.md](PROJECT_REPORT.md) for the project report and RQT results.
