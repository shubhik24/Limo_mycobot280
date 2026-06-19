import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():
    # Package directories
    limo_gazebo_sim_dir = get_package_share_directory('limo_gazebo_sim')
    limo_description_dir = get_package_share_directory('limo_description')
    gazebo_ros_dir = get_package_share_directory('gazebo_ros')

    # Get the share directory paths (containing the model packages)
    limo_share = os.path.dirname(limo_description_dir)

    # Prepend paths to GAZEBO_MODEL_PATH so Gazebo can resolve package:// URLs
    gazebo_model_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    if not gazebo_model_path:
        gazebo_model_path = '/usr/share/gazebo-11/models'

    if limo_share not in gazebo_model_path:
        gazebo_model_path = limo_share + ':' + gazebo_model_path if gazebo_model_path else limo_share

    os.environ['GAZEBO_MODEL_PATH'] = gazebo_model_path

    # Launch configurations
    world_path = LaunchConfiguration('world')
    x_pose = LaunchConfiguration('x')
    y_pose = LaunchConfiguration('y')
    z_pose = LaunchConfiguration('z')
    yaw_pose = LaunchConfiguration('yaw')

    # Declare launch arguments
    world_arg = DeclareLaunchArgument(
        name='world',
        default_value=os.path.join(limo_gazebo_sim_dir, 'worlds', 'empty.world'),
        description='Path to the Gazebo world file'
    )
    x_arg = DeclareLaunchArgument(name='x', default_value='0.0', description='Initial X position of robot')
    y_arg = DeclareLaunchArgument(name='y', default_value='0.0', description='Initial Y position of robot')
    z_arg = DeclareLaunchArgument(name='z', default_value='0.15', description='Initial Z position of robot')
    yaw_arg = DeclareLaunchArgument(name='yaw', default_value='0.0', description='Initial Yaw orientation of robot')

    # Gazebo Launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_dir, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world_path}.items()
    )

    # Robot Description using Xacro
    robot_description_content = Command([
        'xacro ',
        os.path.join(limo_description_dir, 'urdf', 'limo_four_diff.xacro')
    ])

    # Robot State Publisher Node
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'robot_description': robot_description_content
        }]
    )

    # Spawn Entity Node
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'limo',
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose,
            '-Y', yaw_pose
        ],
        output='screen'
    )

    # RViz2 Node
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(limo_description_dir, 'rviz', 'model_display.rviz')]
    )

    return LaunchDescription([
        world_arg,
        x_arg,
        y_arg,
        z_arg,
        yaw_arg,
        gazebo,
        robot_state_publisher,
        spawn_entity,
        rviz
    ])
