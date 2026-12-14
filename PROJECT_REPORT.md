# Smart Turtle Controller - Short Report

**Student name:** Youssef Sameh Samir  
**Course:** ROS 2 Foundations

## Project overview

This project controls a turtle in Turtlesim using ROS 2 nodes, a custom message, parameters, topics, and services. The movement pattern and speed are configured through ROS parameters. The available patterns are circle, square, and spiral.

## System configuration and operation

The core workspace contains three packages:

- `smart_turtle_interface` defines `TurtleCommand`, with `command` and `speed` fields.
- `smart_turtle_py` contains the command publisher, turtle controller, and reset node.
- `smart_turtle_bringup` provides the parameter configuration and launch files.

The workspace was built and tested using ROS 2 Jazzy and Turtlesim. The course description mentions ROS 2 Humble; compatibility with Humble has not been verified. Set the default `pattern` and `speed` in `src/smart_turtle_bringup/config/turtle_param.yaml`, then run:

```bash
cd ~/smart_turtle_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch smart_turtle_bringup smart_turtle.launch.py
```

The publisher reads the parameters and publishes `TurtleCommand` on `/smart_turtle/command` once per second. The controller subscribes to this topic and publishes `Twist` messages on `/turtle1/cmd_vel`. The reset node calls `/reset` and `/clear` every 10 seconds. For square turns, the controller also reads `/turtle1/pose` to track heading.

An optional fourth package, `smart_turtle_gui`, provides a desktop interface. It changes the publisher's parameters using ROS parameter services and can request reset and clear. It is an addition to the three packages in the course description; the basic launch above does not start it.

## Observed results

The workspace build completed successfully for all four packages. Previous ROS command-line checks showed the custom message fields, the expected nodes and topics, and successful reset and clear service calls at approximately 10-second intervals. Live parameter tests showed changed pattern and speed values on `/smart_turtle/command`. A separate controller-rate test measured `/turtle1/cmd_vel` at approximately 50 Hz.

The observations above were made through ROS command-line introspection, not visual inspection of turtle motion. The RQT screenshots below were provided from a separate running session.

## RQT results and analysis

**RQT graph:** The graph shows `/command_publisher` publishing `/smart_turtle/command` to `/turtle_controller`, which publishes `/turtle1/cmd_vel` to `/turtlesim`. The controller also receives `/turtle1/pose` from Turtlesim. `/reset_node` appears without topic edges in this view; it uses services, which are not represented by these topic edges. The graph also contains controller and Gazebo-related nodes from another running ROS system.

![RQT node graph](report_images/rqt_graph.png)

**Topic monitoring:** RQT Topic Monitor shows `/smart_turtle/command` using `smart_turtle_interface/msg/TurtleCommand`, with `command` set to `circle` and `speed` set to `1.0`. The displayed rate at the moment of the screenshot is **0.66 Hz**; this single reading does not establish a sustained rate. The publisher is configured for a 1.0-second timer.

![RQT topic monitor](report_images/rqt_topic_monitor.png)

**Message flow:** The node graph shows the command and velocity topic connections, and the topic monitor shows a live `circle` command at speed `1.0`. The screenshots do not show a parameter change or the contents of `/turtle1/cmd_vel`. In an earlier command-line test, changing publisher parameters produced updated command messages.

**Turtlesim observation:** The student visually observed the turtle moving in a circle and confirmed that reset and trail clearing worked as expected.

**Conclusion:** The RQT graph and topic monitor show the expected core command and velocity connections and a `circle` command with speed `1.0`. The student confirmed the circle motion and reset visually. The screenshots alone do not establish the sustained command publishing rate. The unrelated ROS nodes visible in the graph are not part of this project.
