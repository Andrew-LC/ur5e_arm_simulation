import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, AppendEnvironmentVariable 
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from ament_index_python.packages import get_package_prefix


def generate_launch_description():
    pkg_share = get_package_share_directory("ur_gazebo")
    models_path = os.path.join(pkg_share, "models")

    bridge_config = PathJoinSubstitution(
        [FindPackageShare("ur_gazebo"), "config", "ros_gz_bridge.yaml"]
    )

    world_path = PathJoinSubstitution(
        [FindPackageShare("ur_gazebo"), "world", "world.sdf"]
    )

    use_sim_time_arg = DeclareLaunchArgument(
        "use_sim_time",
        default_value="true",
        description="Use simulation clock",
    )

    x_position = DeclareLaunchArgument(
        "x_position",
        default_value="-1.45",
        description="x position of the model",
    )

    y_position = DeclareLaunchArgument(
        "y_position",
        default_value="0.0",
        description="y position of the model",
    )

    z_position = DeclareLaunchArgument(
        "z_position",
        default_value="0.75",
        description="z position of the model",
    )

    set_gz_resource_path = AppendEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=models_path,
    )

    set_model_gz_resource_path = AppendEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=os.path.join(
            get_package_share_directory('ur_description'),
            'meshes', 'ur5e'
        ),
    )

    set_ur_gz_resource_path = AppendEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=get_package_prefix('ur_description') + '/share',
    )

    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={
            "gz_args": [
                "-r -v 4 ",
                world_path,
                " --physics-engine gz-physics-bullet-featherstone-plugin"
            ]
        }.items(),
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-name", "ur5e",
            "-topic", "/robot_description",
            "-x", LaunchConfiguration("x_position"),
            "-y", LaunchConfiguration("y_position"),
            "-z", LaunchConfiguration("z_position"),
        ],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[
            {"config_file": bridge_config},
            {"use_sim_time": LaunchConfiguration("use_sim_time")},
        ],
        output="screen",
    )

    ros_image_bridge_cmd = Node(
        package='ros_gz_image',
        executable='image_bridge',
        arguments=[
            '/camera/image',
            '/camera/depth_image',
        ],
        remappings=[
            ('/camera/image', '/camera/image_raw'),
            ('/camera/depth_image', '/camera/depth_image'),
        ],
        parameters=[{"use_sim_time": LaunchConfiguration("use_sim_time")}],
    )

    return LaunchDescription([
        use_sim_time_arg,
        x_position,
        y_position,
        z_position,
        set_gz_resource_path,
        set_ur_gz_resource_path,
        gazebo,
        spawn,
        bridge,
        ros_image_bridge_cmd
    ])
