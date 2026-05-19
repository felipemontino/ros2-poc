import sys
import os

# 1. Point to Webots Python API
WEBOTS_HOME = "/Applications/Webots.app"
os.environ['WEBOTS_HOME'] = WEBOTS_HOME
sys.path.append(os.path.join(WEBOTS_HOME, 'Contents/lib/controller/python'))

from controller import Robot
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Quaternion
from nav_msgs.msg import Odometry
import math

class WebotsRos2Bridge(Node):
    def __init__(self, robot):
        super().__init__('webots_bridge')
        self.robot = robot
        self.timestep = int(robot.getBasicTimeStep())
        
        # Motors
        self.left_motor = robot.getDevice('wheel_left_joint')
        self.right_motor = robot.getDevice('wheel_right_joint')
        
        # Sensors
        self.left_sensor = robot.getDevice('wheel_left_joint_sensor')
        self.right_sensor = robot.getDevice('wheel_right_joint_sensor')
        self.imu = robot.getDevice('inertial unit')
        
        if self.left_motor:
            self.left_motor.setPosition(float('inf'))
            self.left_motor.setVelocity(0.0)
        if self.right_motor:
            self.right_motor.setPosition(float('inf'))
            self.right_motor.setVelocity(0.0)
            
        if self.left_sensor: self.left_sensor.enable(self.timestep)
        if self.right_sensor: self.right_sensor.enable(self.timestep)
        if self.imu: self.imu.enable(self.timestep)

        # Odometry State
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.last_left_pos = 0.0
        self.last_right_pos = 0.0
        
        self.subscription = self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.odom_publisher = self.create_publisher(Odometry, '/odom', 10)
        self.cmd_vel = Twist()
        self.get_logger().info('Tiago Bridge started with Wheel Encoders.')

    def cmd_vel_callback(self, msg):
        self.cmd_vel = msg

    def update(self):
        # 1. Update Odometry from Encoders
        if not self.left_sensor or not self.right_sensor or not self.imu:
            return

        left_pos = self.left_sensor.getValue()
        right_pos = self.right_sensor.getValue()
        rpy = self.imu.getRollPitchYaw()
        
        # Tiago rotation is usually rpy[2] or rpy[1] depending on world. 
        # We'll use the one that moves. For now, let's try RPY[2].
        self.yaw = rpy[2] 

        wheel_radius = 0.1 # Tiago wheel radius
        wheel_base = 0.404 # Tiago wheel base
        
        d_left = (left_pos - self.last_left_pos) * wheel_radius
        d_right = (right_pos - self.last_right_pos) * wheel_radius
        d_dist = (d_left + d_right) / 2.0
        
        self.x += d_dist * math.cos(self.yaw)
        self.y += d_dist * math.sin(self.yaw)
        
        self.last_left_pos = left_pos
        self.last_right_pos = right_pos

        # 2. Publish Odometry
        now = self.get_clock().now()
        odom = Odometry()
        odom.header.stamp = now.to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation.z = math.sin(self.yaw / 2.0)
        odom.pose.pose.orientation.w = math.cos(self.yaw / 2.0)
        self.odom_publisher.publish(odom)

        if not hasattr(self, 'last_log_time') or (now - self.last_log_time).nanoseconds > 1e9:
            self.get_logger().info(f"Odom: x={self.x:.2f}, y={self.y:.2f}, yaw={self.yaw:.2f}")
            self.last_log_time = now

        # 3. Control Motors
        v = self.cmd_vel.linear.x
        omega = self.cmd_vel.angular.z
        left_speed = (v - (omega * wheel_base / 2.0)) / wheel_radius
        right_speed = (v + (omega * wheel_base / 2.0)) / wheel_radius
        if self.left_motor: self.left_motor.setVelocity(left_speed)
        if self.right_motor: self.right_motor.setVelocity(right_speed)

def main():
    rclpy.init()
    robot = Robot()
    bridge = WebotsRos2Bridge(robot)
    
    while robot.step(bridge.timestep) != -1 and rclpy.ok():
        rclpy.spin_once(bridge, timeout_sec=0)
        bridge.update()

    rclpy.shutdown()

if __name__ == '__main__':
    main()
