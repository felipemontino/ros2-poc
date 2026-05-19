import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

def main():
    rclpy.init()
    node = Node('test_move')
    pub = node.create_publisher(Twist, '/cmd_vel', 10)
    
    msg = Twist()
    msg.linear.x = 0.5
    msg.angular.z = 1.0
    
    print("Publishing move command. Press Ctrl+C to stop.")
    try:
        while rclpy.ok():
            pub.publish(msg)
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
