#!/usr/bin/env python3
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Get TurtleBot3 package directory
    turtlebot3_gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    
    # Robot configurations
    robots = [
        {'name': 'robot1', 'x': 0.0, 'y': 0.0, 'z': 0.01, 'yaw': 0.0},
        {'name': 'robot2', 'x': 2.0, 'y': 0.0, 'z': 0.01, 'yaw': 0.0},
        {'name': 'robot3', 'x': -2.0, 'y': 0.0, 'z': 0.01, 'yaw': 0.0},
    ]
    
    launch_description = LaunchDescription()
    
    # Launch Gazebo world
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                turtlebot3_gazebo_dir,
                'launch',
                'empty_world.launch.py'
            ])
        ])
    )
    launch_description.add_action(gazebo_launch)
    
    # Spawn each robot
    for robot in robots:
        spawn_robot = Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', robot['name'],
                '-topic', f"/{robot['name']}/robot_description",
                '-x', str(robot['x']),
                '-y', str(robot['y']),
                '-z', str(robot['z']),
                '-Y', str(robot['yaw']),
            ],
            output='screen',
        )
        launch_description.add_action(spawn_robot)
        
        # Robot state publisher for each robot
        robot_state_publisher = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name=f"{robot['name']}_state_publisher",
            namespace=robot['name'],
            parameters=[{
                'use_sim_time': True,
                'robot_description': open(
                    os.path.join(
                        get_package_share_directory('turtlebot3_description'),
                        'urdf',
                        'turtlebot3_burger.urdf'
                    )
                ).read()
            }],
        )
        launch_description.add_action(robot_state_publisher)
    
    return launch_description
