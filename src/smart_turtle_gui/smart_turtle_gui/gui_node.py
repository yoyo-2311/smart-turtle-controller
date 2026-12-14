#!/usr/bin/env python3

import sys

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

import rclpy
from rcl_interfaces.msg import ParameterType
from rcl_interfaces.srv import GetParameters, SetParameters
from rclpy.node import Node
from rclpy.parameter import Parameter
from std_srvs.srv import Empty


class GuiRosNode(Node):
    def __init__(self):
        super().__init__('smart_turtle_gui')
        self.set_parameters_client = self.create_client(
            SetParameters, '/command_publisher/set_parameters')
        self.get_parameters_client = self.create_client(
            GetParameters, '/command_publisher/get_parameters')
        self.reset_client = self.create_client(Empty, '/reset')
        self.clear_client = self.create_client(Empty, '/clear')


class SmartTurtleWindow(QMainWindow):
    PATTERNS = [('Circle', 'circle'), ('Square', 'square'), ('Spiral', 'spiral')]

    def __init__(self, ros_node):
        super().__init__()
        self.ros_node = ros_node
        self.get_parameters_future = None
        self.shutdown_complete = False

        self.setWindowTitle('Smart Turtle Controller')
        self.setMinimumWidth(500)
        self._build_interface()

        self.spin_timer = QTimer(self)
        self.spin_timer.timeout.connect(self.spin_ros_once)
        self.spin_timer.start(20)

        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.refresh_status)
        self.status_timer.start(500)
        self.refresh_status()

    def _build_interface(self):
        central_widget = QWidget()
        central_widget.setStyleSheet(
            'QMainWindow { background: #f5f7fa; }'
            'QGroupBox { font-weight: bold; border: 1px solid #d7dce2; '
            'border-radius: 7px; margin-top: 12px; padding: 12px; }'
            'QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }'
            'QPushButton { background: #2563eb; color: white; border: none; '
            'border-radius: 5px; padding: 9px 14px; font-weight: bold; }'
            'QPushButton:hover { background: #1d4ed8; }'
            'QPushButton#resetButton { background: #b91c1c; }'
            'QPushButton#resetButton:hover { background: #991b1b; }'
            'QLabel#connectionStatus { font-weight: bold; }')
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel('Smart Turtle Controller')
        title.setStyleSheet('font-size: 24px; font-weight: bold; color: #172554;')
        subtitle = QLabel('Set a movement pattern and speed for the running ROS 2 system.')
        subtitle.setStyleSheet('color: #475569;')
        layout.addWidget(title)
        layout.addWidget(subtitle)

        controls_group = QGroupBox('Movement Controls')
        controls_layout = QVBoxLayout(controls_group)
        form_layout = QFormLayout()

        self.pattern_selector = QComboBox()
        for display_name, _ in self.PATTERNS:
            self.pattern_selector.addItem(display_name)
        form_layout.addRow('Pattern:', self.pattern_selector)

        speed_layout = QHBoxLayout()
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(2, 50)
        self.speed_slider.setSingleStep(1)
        self.speed_slider.setValue(10)
        self.speed_slider.valueChanged.connect(self.update_speed_label)
        self.speed_value_label = QLabel('1.0')
        self.speed_value_label.setMinimumWidth(42)
        self.speed_value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        speed_layout.addWidget(self.speed_slider)
        speed_layout.addWidget(self.speed_value_label)
        form_layout.addRow('Speed:', speed_layout)
        controls_layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.apply_button = QPushButton('Apply')
        self.apply_button.clicked.connect(self.apply_settings)
        self.reset_button = QPushButton('Reset Turtle Now')
        self.reset_button.setObjectName('resetButton')
        self.reset_button.clicked.connect(self.reset_turtle_now)
        button_layout.addWidget(self.apply_button)
        button_layout.addWidget(self.reset_button)
        controls_layout.addLayout(button_layout)
        layout.addWidget(controls_group)

        status_group = QGroupBox('Status')
        status_layout = QVBoxLayout(status_group)
        self.connection_status_label = QLabel('Not found — is the system launched?')
        self.connection_status_label.setObjectName('connectionStatus')
        status_layout.addWidget(self.connection_status_label)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        status_layout.addWidget(divider)

        status_grid = QGridLayout()
        self.current_pattern_label = QLabel('—')
        self.current_speed_label = QLabel('—')
        self.last_pattern_label = QLabel('—')
        self.last_speed_label = QLabel('—')
        status_grid.addWidget(QLabel('Current Pattern:'), 0, 0)
        status_grid.addWidget(self.current_pattern_label, 0, 1)
        status_grid.addWidget(QLabel('Current Speed:'), 1, 0)
        status_grid.addWidget(self.current_speed_label, 1, 1)
        status_grid.addWidget(QLabel('Last Applied Pattern:'), 2, 0)
        status_grid.addWidget(self.last_pattern_label, 2, 1)
        status_grid.addWidget(QLabel('Last Applied Speed:'), 3, 0)
        status_grid.addWidget(self.last_speed_label, 3, 1)
        status_layout.addLayout(status_grid)

        self.action_status_label = QLabel('Ready.')
        self.action_status_label.setStyleSheet('color: #475569;')
        status_layout.addWidget(self.action_status_label)
        layout.addWidget(status_group)
        layout.addStretch()

    def selected_pattern(self):
        return self.PATTERNS[self.pattern_selector.currentIndex()][1]

    def selected_speed(self):
        return self.speed_slider.value() / 10.0

    def update_speed_label(self):
        self.speed_value_label.setText(f'{self.selected_speed():.1f}')

    def spin_ros_once(self):
        if rclpy.ok():
            rclpy.spin_once(self.ros_node, timeout_sec=0.0)

    def refresh_status(self):
        connected = self.ros_node.set_parameters_client.service_is_ready()
        if connected:
            self.connection_status_label.setText('Connected to command_publisher')
            self.connection_status_label.setStyleSheet('color: #15803d;')
            self.request_current_parameters()
        else:
            self.connection_status_label.setText('Not found — is the system launched?')
            self.connection_status_label.setStyleSheet('color: #b91c1c;')

    def request_current_parameters(self):
        if self.get_parameters_future is not None and not self.get_parameters_future.done():
            return
        if not self.ros_node.get_parameters_client.service_is_ready():
            return

        request = GetParameters.Request()
        request.names = ['pattern', 'speed']
        self.get_parameters_future = self.ros_node.get_parameters_client.call_async(request)
        self.get_parameters_future.add_done_callback(self.update_current_parameters)

    def update_current_parameters(self, future):
        try:
            values = future.result().values
            if len(values) != 2:
                return
            if values[0].type == ParameterType.PARAMETER_STRING:
                self.current_pattern_label.setText(values[0].string_value)
            if values[1].type == ParameterType.PARAMETER_DOUBLE:
                self.current_speed_label.setText(f'{values[1].double_value:.1f}')
        except Exception as error:
            self.action_status_label.setText(f'Could not read parameters: {error}')

    def apply_settings(self):
        if not self.ros_node.set_parameters_client.service_is_ready():
            self.action_status_label.setText('command_publisher is not available.')
            return

        pattern = self.selected_pattern()
        speed = self.selected_speed()
        request = SetParameters.Request()
        request.parameters = [
            Parameter('pattern', Parameter.Type.STRING, pattern).to_parameter_msg(),
            Parameter('speed', Parameter.Type.DOUBLE, speed).to_parameter_msg(),
        ]
        future = self.ros_node.set_parameters_client.call_async(request)
        future.add_done_callback(lambda result: self.apply_result(result, pattern, speed))
        self.action_status_label.setText('Applying settings...')

    def apply_result(self, future, pattern, speed):
        try:
            results = future.result().results
            if all(result.successful for result in results):
                self.last_pattern_label.setText(pattern)
                self.last_speed_label.setText(f'{speed:.1f}')
                self.action_status_label.setText('Settings applied.')
                self.request_current_parameters()
            else:
                reasons = [result.reason for result in results if not result.successful]
                self.action_status_label.setText('Could not apply settings: ' + '; '.join(reasons))
        except Exception as error:
            self.action_status_label.setText(f'Could not apply settings: {error}')

    def reset_turtle_now(self):
        reset_ready = self.ros_node.reset_client.service_is_ready()
        clear_ready = self.ros_node.clear_client.service_is_ready()
        if not reset_ready or not clear_ready:
            self.action_status_label.setText('Reset services are not available.')
            return

        reset_future = self.ros_node.reset_client.call_async(Empty.Request())
        clear_future = self.ros_node.clear_client.call_async(Empty.Request())
        reset_future.add_done_callback(lambda future: self.reset_result(future, '/reset'))
        clear_future.add_done_callback(lambda future: self.reset_result(future, '/clear'))
        self.action_status_label.setText('Reset and clear requested...')

    def reset_result(self, future, service_name):
        try:
            future.result()
            self.action_status_label.setText(f'{service_name} succeeded.')
        except Exception as error:
            self.action_status_label.setText(f'{service_name} failed: {error}')

    def shutdown_ros(self):
        if self.shutdown_complete:
            return
        self.shutdown_complete = True
        self.spin_timer.stop()
        self.status_timer.stop()
        self.ros_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    def closeEvent(self, event):
        self.shutdown_ros()
        event.accept()


def main(args=None):
    rclpy.init(args=args)
    application = QApplication(sys.argv)
    ros_node = GuiRosNode()
    window = SmartTurtleWindow(ros_node)
    application.aboutToQuit.connect(window.shutdown_ros)
    window.show()
    return application.exec_()


if __name__ == '__main__':
    main()
