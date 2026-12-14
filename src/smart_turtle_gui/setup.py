from setuptools import find_packages, setup

package_name = 'smart_turtle_gui'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@example.com',
    description='PyQt5 desktop GUI for the Smart Turtle Controller.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'gui_node = smart_turtle_gui.gui_node:main',
        ],
    },
)
