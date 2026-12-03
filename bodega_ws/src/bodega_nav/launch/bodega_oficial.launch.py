"""Launch an official TurtleBot3 Gazebo world as a fallback."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    official_launch = PathJoinSubstitution([
        FindPackageShare('turtlebot3_gazebo'),
        'launch',
        LaunchConfiguration('entorno'),
    ])

    return LaunchDescription([
        DeclareLaunchArgument(
            'entorno',
            default_value='turtlebot3_world.launch.py',
            choices=['turtlebot3_world.launch.py', 'turtlebot3_house.launch.py'],
            description='Entorno oficial de TurtleBot3 para Gazebo Sim',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(official_launch),
            launch_arguments={'use_sim_time': 'true'}.items(),
        ),
    ])
