"""Abre Nav2 y RViz con el mapa estático de la bodega ampliada."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    bodega = Path(get_package_share_directory('bodega_nav'))
    nav2 = Path(get_package_share_directory('nav2_bringup'))
    params = RewrittenYaml(
        source_file=str(nav2 / 'params' / 'nav2_params.yaml'),
        param_rewrites={
            'amcl.ros__parameters.set_initial_pose': 'true',
            'amcl.ros__parameters.initial_pose.x': '0.0',
            'amcl.ros__parameters.initial_pose.y': '0.0',
            'amcl.ros__parameters.initial_pose.z': '0.0',
            'amcl.ros__parameters.initial_pose.yaw': '0.0',
        },
        convert_types=True,
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(nav2 / 'launch' / 'bringup_launch.py')),
        launch_arguments={
            'map': str(bodega / 'maps' / 'bodega_ampliada.yaml'),
            'params_file': params,
            'use_sim_time': 'true',
            'autostart': 'true',
            'slam': 'false',
            'use_keepout_zones': 'false',
            'use_speed_zones': 'false',
        }.items(),
    )
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', str(nav2 / 'rviz' / 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(LaunchConfiguration('rviz')),
        output='screen',
    )
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false']),
        navigation,
        rviz,
    ])
