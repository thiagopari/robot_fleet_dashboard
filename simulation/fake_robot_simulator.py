#!/usr/bin/env python3
"""
Fake Robot Simulator
Publishes simulated robot data to ROS2 topics without requiring Gazebo.
Perfect for testing the dashboard!
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import BatteryState
from geometry_msgs.msg import Pose, Twist, Point, Quaternion
import math
import random
import time


class FakeRobotSimulator(Node):
    def __init__(self, robot_name='robot1', start_x=0.0, start_y=0.0):
        super().__init__(f'{robot_name}_simulator')
        
        self.robot_name = robot_name
        self.x = start_x
        self.y = start_y
        self.theta = random.uniform(0, 2 * math.pi)
        
        # Random movement parameters
        self.linear_velocity = random.uniform(0.1, 0.3)
        self.angular_velocity = random.uniform(-0.2, 0.2)
        self.battery_percentage = random.uniform(50, 100)
        
        # Publishers
        self.odom_pub = self.create_publisher(
            Odometry,
            f'/{robot_name}/odom',
            10
        )
        
        self.battery_pub = self.create_publisher(
            BatteryState,
            f'/{robot_name}/battery_state',
            10
        )
        
        # Timers
        self.odom_timer = self.create_timer(0.1, self.publish_odometry)  # 10 Hz
        self.battery_timer = self.create_timer(1.0, self.publish_battery)  # 1 Hz
        self.movement_timer = self.create_timer(2.0, self.update_movement)  # Change direction every 2s
        
        self.get_logger().info(f'Fake robot simulator started for {robot_name}')
        self.get_logger().info(f'Publishing to /{robot_name}/odom and /{robot_name}/battery_state')
    
    def update_movement(self):
        """Randomly change movement direction"""
        # Sometimes change direction
        if random.random() < 0.3:
            self.angular_velocity = random.uniform(-0.5, 0.5)
        
        # Sometimes stop
        if random.random() < 0.1:
            self.linear_velocity = 0.0
            self.angular_velocity = 0.0
        else:
            self.linear_velocity = random.uniform(0.1, 0.3)
    
    def publish_odometry(self):
        """Publish odometry message"""
        # Update position based on velocity
        dt = 0.1  # 10 Hz
        
        self.theta += self.angular_velocity * dt
        self.x += self.linear_velocity * math.cos(self.theta) * dt
        self.y += self.linear_velocity * math.sin(self.theta) * dt
        
        # Keep robot within bounds (-10 to 10)
        if abs(self.x) > 10:
            self.x = 0.0
        if abs(self.y) > 10:
            self.y = 0.0
        
        # Create odometry message
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = f'{self.robot_name}_base_link'
        
        # Position
        odom.pose.pose.position = Point(x=self.x, y=self.y, z=0.0)
        
        # Orientation (quaternion from yaw)
        qz = math.sin(self.theta / 2)
        qw = math.cos(self.theta / 2)
        odom.pose.pose.orientation = Quaternion(x=0.0, y=0.0, z=qz, w=qw)
        
        # Velocity
        odom.twist.twist.linear.x = self.linear_velocity
        odom.twist.twist.angular.z = self.angular_velocity
        
        self.odom_pub.publish(odom)
    
    def publish_battery(self):
        """Publish battery state message"""
        # Slowly drain battery
        self.battery_percentage -= random.uniform(0.05, 0.2)
        
        # Reset if too low
        if self.battery_percentage < 10:
            self.battery_percentage = random.uniform(80, 100)
            self.get_logger().info(f'{self.robot_name} battery recharged!')
        
        # Create battery message
        battery = BatteryState()
        battery.header.stamp = self.get_clock().now().to_msg()
        battery.percentage = self.battery_percentage / 100.0  # 0-1 range
        battery.voltage = 12.0 - (1 - battery.percentage) * 2.0  # 10-12V
        battery.current = -0.5 - random.uniform(0, 0.5)  # Discharging
        battery.charge = battery.percentage * 2.5  # Ah
        battery.capacity = 2.5  # Ah
        battery.design_capacity = 2.5  # Ah
        battery.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
        battery.power_supply_health = BatteryState.POWER_SUPPLY_HEALTH_GOOD
        
        self.battery_pub.publish(battery)


def main(args=None):
    rclpy.init(args=args)
    
    # Create 3 fake robots at different starting positions
    robots = [
        FakeRobotSimulator('robot1', start_x=0.0, start_y=0.0),
        FakeRobotSimulator('robot2', start_x=3.0, start_y=0.0),
        FakeRobotSimulator('robot3', start_x=-3.0, start_y=0.0),
    ]
    
    # Use MultiThreadedExecutor to run all nodes
    from rclpy.executors import MultiThreadedExecutor
    executor = MultiThreadedExecutor()
    
    for robot in robots:
        executor.add_node(robot)
    
    try:
        print("\n" + "="*60)
        print("🤖 Fake Robot Simulator Running!")
        print("="*60)
        print("\nSimulating 3 robots:")
        print("  - robot1 at (0, 0)")
        print("  - robot2 at (3, 0)")
        print("  - robot3 at (-3, 0)")
        print("\nPublishing to:")
        print("  - /robot1/odom, /robot1/battery_state")
        print("  - /robot2/odom, /robot2/battery_state")
        print("  - /robot3/odom, /robot3/battery_state")
        print("\nPress Ctrl+C to stop")
        print("="*60 + "\n")
        
        executor.spin()
    except KeyboardInterrupt:
        print("\n\nShutting down fake robot simulator...")
    finally:
        for robot in robots:
            robot.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
