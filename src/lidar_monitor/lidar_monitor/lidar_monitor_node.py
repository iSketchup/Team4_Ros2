import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

class LidarMonitor(Node):
    def __init__(self):
        super().__init__('lidar_monitor')

        self.subscription = self.create_subscription(LaserScan, '/scan', self.scanner_callback, 10)
        self.get_logger().info('---------------------------------------------------------------------')
        self.get_logger().info('Lidar Monitor started...')
        self.get_logger().info('---------------------------------------------------------------------')

    def scanner_callback(self, msg):
        ranges = msg.ranges
        center_index = len(ranges)//2

        distance = ranges[center_index]
        self.get_logger().info(type(distance))
        if math.isfinite(distance):
            self.get_logger().info(f'Lidar Monitor received distance: {distance:.2f}m')

def main(args=None):
    rclpy.init(args=args)
    node = LidarMonitor()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
