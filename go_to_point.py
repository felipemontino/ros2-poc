import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import sys

class GoToPoint(Node):
    def __init__(self, target_x, target_y):
        super().__init__('go_to_point')
        self.target_x = float(target_x)
        self.target_y = float(target_y)
        
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        
        self.timer = self.create_timer(0.1, self.control_loop)
        self.get_logger().info(f'Target set to: {self.target_x}, {self.target_y}')

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        # Convert quaternion to yaw
        q = msg.pose.pose.orientation
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        
        # We use the standard conversion now as the bridge handles the offset
        self.current_yaw = math.atan2(siny_cosp, cosy_cosp)

    def control_loop(self):
        dist_to_target = math.sqrt((self.target_x - self.current_x)**2 + (self.target_y - self.current_y)**2)
        angle_to_target = math.atan2(self.target_y - self.current_y, self.target_x - self.current_x)
        
        angle_diff = angle_to_target - self.current_yaw
        # Normalize angle
        while angle_diff > math.pi: angle_diff -= 2*math.pi
        while angle_diff < -math.pi: angle_diff += 2*math.pi

        msg = Twist()
        
        if dist_to_target < 0.15:
            self.get_logger().info('Goal Reached!')
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.publisher.publish(msg)
            sys.exit(0)

        # Determine angular command
        if abs(angle_diff) > 0.2:
            angular_vel = 1.0 if angle_diff > 0 else -1.0
            linear_vel = 0.0
        else:
            angular_vel = 0.5 * angle_diff
            linear_vel = min(0.3, 0.4 * dist_to_target)

        # Log details to see if rotation is helping or hurting
        now = self.get_clock().now()
        if not hasattr(self, 'last_log_time') or (now - self.last_log_time).nanoseconds > 0.5e9:
            self.get_logger().info(f"TargetAng: {angle_to_target:.2f}, Yaw: {self.current_yaw:.2f}, Diff: {angle_diff:.2f}, Cmd: {angular_vel:.2f}")
            self.last_log_time = now

        msg.angular.z = angular_vel
        msg.linear.x = linear_vel
        self.publisher.publish(msg)

def main():
    if len(sys.argv) < 3:
        print("Usage: python go_to_point.py <x> <y>")
        return

    rclpy.init()
    node = GoToPoint(sys.argv[1], sys.argv[2])
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
