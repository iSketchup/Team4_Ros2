from typing import cast

import rclpy
from geometry_msgs.msg import Twist, TwistStamped
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class motor_controller(Node):
    def __init__(self):
        super().__init__('cmd_vel_filter')

        # Parameter mit Standardwert
        self.declare_parameter('max_linear', 0.22) # m/s
        self.declare_parameter('max_angular', 2.84) # rad/s

        # Nach so vielen Sekunden ohne Befehl wird gestoppt
        self.declare_parameter('timeout', 0.1)
        self.last_cmd_time = self.get_clock().now()
        self.stopped = True

        self.declare_parameter('stop_distance', 0.3)
        self.front_min = float('inf') # inf = unendlich
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        self.get_logger().info('debug started')

        # Ausgang: Typ, Topic, Warteschlangengröße
        self.pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        # Eingang: bei jeder Nachricht wird on_cmd aufgerufen
        self.sub = self.create_subscription(
            Twist, '/cmd_vel_key', self.on_cmd, 10)

        self.get_logger().info(
            f'Limits: linear={self.get_parameter("max_linear").value}, '
            f'angular={self.get_parameter("max_angular").value}'
        )

        # Ruft watchdog 10-mal pro Sekunde auf
        self.timer = self.create_timer(0.1, self.watchdog)


    def on_cmd(self, msg):

        out = TwistStamped()
        out.header.stamp = self.get_clock().now().to_msg()
        out.header.frame_id = 'base_link'

        max_lin = self.get_parameter('max_linear').value
        max_ang = self.get_parameter('max_angular').value

        # Wert auf den Bereich -max bis +max beschränken
        msg.linear.x = max(-max_lin, min(msg.linear.x, max_lin))
        msg.angular.z = max(-max_ang, min(msg.angular.z, max_ang))

        self.last_cmd_time = self.get_clock().now()
        self.stopped = False

        stop_distance = self.get_parameter('stop_distance').value
        if msg.linear.x > 0 and self.front_min < stop_distance:
            msg.linear.x = 0.0
            self.get_logger().warn("Hindernis vorne, Vorwärtsfahrt gesperrt")

        out.twist = msg
        self.pub.publish(out)

    def watchdog(self):
        timeout = self.get_parameter('timeout').value
        elapsed_time = (self.get_clock().now() - self.last_cmd_time).nanoseconds / 1000000000
        if elapsed_time > timeout and not self.stopped:
            stop = TwistStamped() # neue leere Fahrnachricht
            stop.header.stamp = self.get_clock().now().to_msg()
            stop.header.frame_id = 'base_link' # Koordinatensystem des Roboters verwenden
            self.pub.publish(stop)
            self.stopped = True
            self.get_logger().warn('Watchdog: kein Befehl, Roboter gestoppt')

    def scan_callback(self, scan):
        front = scan.ranges[0:31] + scan.ranges[-30:]
        valid = []
        for i in front:
            if i > 0.0:
                valid.append(i)
        if valid:
            self.front_min = min(valid)
        else:
            self.front_min = float('inf')

def main():
    rclpy.init()
    node = motor_controller()
    try:
        rclpy.spin(node)  # wartet auf Nachrichten, bis Strg+C
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()
