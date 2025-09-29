#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import TransformStamped
import tf2_ros


class IMUTfBroadcaster(Node):
    def __init__(self):
        super().__init__('tf_broadcaster_imu')

        # Parameters
        self.declare_parameter('parent_frame', 'base_link')
        self.declare_parameter('child_frame', 'imu_link')

        self.parent_frame = self.get_parameter('parent_frame').value
        self.child_frame = self.get_parameter('child_frame').value

        # TF Broadcaster
        self.br = tf2_ros.TransformBroadcaster(self)

        # Subscriber
        self.create_subscription(Imu, '/imu/data', self.handle_imu_pose, 10)

        self.get_logger().info(
            f"IMU TF Broadcaster started: {self.parent_frame} -> {self.child_frame}"
        )

    def handle_imu_pose(self, msg: Imu):
        t = TransformStamped()

        # Header
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = self.parent_frame
        t.child_frame_id = self.child_frame

        # Translation (IMU gắn cứng nên để 0,0,0 hoặc chỉnh theo robot của bạn)
        t.transform.translation.x = 0.0
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0

        # Orientation lấy trực tiếp từ IMU
        t.transform.rotation = msg.orientation

        # Gửi TF
        self.br.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = IMUTfBroadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
