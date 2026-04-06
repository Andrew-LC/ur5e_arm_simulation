import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("ur_gazebo"), "launch", "gazebo.launch.py")
        )
    )

    # Delay moveit launch so gazebo is fully up and GZ_SIM_RESOURCE_PATH is set
    moveit_launch = TimerAction(
        period=3.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(get_package_share_directory("ur5e_moveit_config"), "launch", "ur5e_moveit.launch.py")
                ),
                launch_arguments={"use_sim_time": "true"}.items(),
            )
        ],
    )

    return LaunchDescription([
        gazebo_launch,
        moveit_launch,
    ])
