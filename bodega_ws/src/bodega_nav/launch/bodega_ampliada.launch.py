"""Inicia la bodega ampliada y el TurtleBot3 Burger en Gazebo Sim."""

from pathlib import Path
from shlex import quote

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import IfElseSubstitution, LaunchConfiguration


def generate_launch_description():
    bodega = Path(get_package_share_directory('bodega_nav'))
    turtlebot3 = Path(get_package_share_directory('turtlebot3_gazebo'))
    ros_gz = Path(get_package_share_directory('ros_gz_sim'))

    world = bodega / 'worlds' / 'bodega_ampliada.sdf'
    server_args = IfElseSubstitution(
        LaunchConfiguration('gui'),
        if_value='',
        else_value='-s --headless-rendering ',
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(ros_gz / 'launch' / 'gz_sim.launch.py')),
        launch_arguments={
            'gz_args': ['-r ', server_args, quote(str(world))],
            'on_exit_shutdown': 'true',
        }.items(),
    )
    robot_state = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(turtlebot3 / 'launch' / 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': 'true'}.items(),
    )
    spawn = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(turtlebot3 / 'launch' / 'spawn_turtlebot3.launch.py')),
        launch_arguments={'x_pose': '-5.6', 'y_pose': '-3.7'}.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', choices=['true', 'false']),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', str(turtlebot3 / 'models')),
        gazebo,
        robot_state,
        spawn,
    ])
