import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys

class RobotRemote(Node):
    def __init__(self, linear_v, angular_v):
        super().__init__('robot_remote')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        # Timer to keep publishing so the robot doesn't stop due to a watchdog
        self.msg = Twist()
        self.msg.linear.x = float(linear_v)
        self.msg.angular.z = float(angular_v)
        self.timer = self.create_timer(0.1, self.timer_callback)
        
        mode = "STOPPING" if linear_v == 0 and angular_v == 0 else "MOVING"
        self.get_logger().info(f'Remote set to {mode} (Linear: {linear_v}, Angular: {angular_v})')

    def timer_callback(self):
        self.publisher_.publish(self.msg)

def main():
    if len(sys.argv) < 3:
        print("Usage: python remote.py <linear_velocity> <angular_velocity>")
        return

    rclpy.init()
    remote = RobotRemote(sys.argv[1], sys.argv[2])
    try:
        rclpy.spin(remote)
    except KeyboardInterrupt:
        pass
    remote.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
