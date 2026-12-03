import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    pkg_bodega = get_package_share_directory('bodega_nav')
    pkg_tb3_gz = get_package_share_directory('turtlebot3_gazebo')
    pkg_ros_gz = get_package_share_directory('ros_gz_sim')

    world_file = os.path.join(pkg_bodega, 'worlds', 'bodega_propia.sdf')

    # 1. Lanzar Gazebo con tu bodega
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # 2. Publicar el estado del robot (TF y URDF)
    robot_state_pub = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_tb3_gz, 'launch', 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': 'true'}.items(),
    )

    # 3. Insertar el TurtleBot3 en el Punto A (-4.0, 0.0)
    spawn_tb3 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_tb3_gz, 'launch', 'spawn_turtlebot3.launch.py')
        ),
        launch_arguments={'x_pose': '-4.0', 'y_pose': '0.0'}.items(),
    )

    return LaunchDescription([gz_sim, robot_state_pub, spawn_tb3])
