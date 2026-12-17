import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')

        self.publisher = self.create_publisher(Twist, '/cmd_vel_key', 10)

        self.declare_parameter('linear_speed', 0.05)
        self.declare_parameter('angular_speed', 0.8)

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value

        self.current_key = None
        self.last_key_time = self.get_clock().now()
        self.key_timeout = 0.3

        self.old_settings = termios.tcgetattr(sys.stdin)

        tty.setcbreak(sys.stdin.fileno())

        self.timer = self.create_timer(0.1, self.publish_velocity)

        self.get_logger().info('---------------------------------------------------------------------')
        self.get_logger().info('Tastatur Steuerung:')
        self.get_logger().info('W/S || Pfeil nach oben / Pfeil nach unten --> Vorwärts/Rückwärts')
        self.get_logger().info('A/D || Pfeil nach links / Pfeil nach rechts --> links/rechts')
        self.get_logger().info('---------------------------------------------------------------------')


    def read_keyboard(self):
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1).lower()
        return None


    def publish_velocity(self):
        key = self.read_keyboard()

        if key is not None:
            self.current_key = key
            self.last_key_time = self.get_clock().now()

        elapsed = (self.get_clock().now() - self.last_key_time).nanoseconds / 1e9

        if elapsed > self.key_timeout:
            self.current_key = None


        msg = Twist()

        print(self.current_key)
        print(self.angular_speed)
        print(self.linear_speed)
        if self.current_key == 'w':
            msg.linear.x = -self.linear_speed
        if self.current_key == 's':
            msg.linear.x = self.linear_speed
        if self.current_key == 'a':
            msg.angular.z = self.angular_speed
        if self.current_key == 'd':
            msg.angular.z = -self.angular_speed
        if self.current_key == '1':
            # increase linear speed
            self.linear_speed = 0.08
        if self.current_key == '2':
            # increase linear speed
            self.linear_speed = 0.10
            pass
        if self.current_key == '3':
            self.linear_speed = 0.12
            # increase linear speed
            pass
        if self.current_key == '4':
            self.linear_speed = 0.14
            # increase linear speed
            pass
        if self.current_key == '5':
            self.linear_speed = 0.16
            # increase linear speed
            pass
        if self.current_key == '6':
            self.linear_speed = 0.18
            # increase linear speed
            pass
        if self.current_key == '7':
            self.linear_speed = 0.20
            # increase linear speed
            pass
        if self.current_key == '8':
            self.linear_speed = 0.22
            # increase linear speed
            pass
        if self.current_key == '9':
            self.linear_speed = 0.24
            # increase linear speed
            pass
        if self.current_key == '0':
            self.linear_speed = 0.26
            # increase linear speed
            pass
        if self.current_key == 'q':
            self.stop()
            self.shutdown()
            self.destroy_node()
            rclpy.shutdown()
            return
        elif self.current_key == ' ':
            self.current_key = None
        self.publisher.publish(msg)


    def stop(self):
        self.publisher.publish(Twist())

    def shutdown(self):
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)


def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.shutdown()
        node.destroy_node()
if __name__ == '__main__':
    main()
