import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class RobotMover(Node):
    def __init__(self):
        super().__init__('robot_mover')
        # Most Webots ROS 2 robots listen on the /cmd_vel topic
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.move_callback)
        self.get_logger().info('Robot Mover Node started. Sending commands to /cmd_vel...')

    def move_callback(self):
        msg = Twist()
        msg.linear.x = 0.5   # Move forward at 0.5 m/s
        msg.angular.z = 0.1  # Turn slightly
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    mover = RobotMover()
    try:
        rclpy.spin(mover)
    except KeyboardInterrupt:
        pass
    mover.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
