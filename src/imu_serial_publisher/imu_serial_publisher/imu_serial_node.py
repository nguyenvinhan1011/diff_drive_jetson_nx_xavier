#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import serial
from sensor_msgs.msg import Imu, Temperature
from transformations import quaternion_about_axis
import numpy as np


class IMUSerialNode(Node):
    def __init__(self):
        super().__init__('imu_serial_node')

        # Declare params
        self.declare_parameter('port', '/dev/ttyACM1')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('imu_frame', 'imu_link')

        port = self.get_parameter('port').value
        baud = self.get_parameter('baudrate').value
        self.IMU_FRAME = self.get_parameter('imu_frame').value

        # Serial init
        self.ser = serial.Serial(port, baud, timeout=1)

        # Publishers
        self.imu_pub = self.create_publisher(Imu, 'imu/data', 10)
        self.temp_pub = self.create_publisher(Temperature, 'temperature', 10)

        # Timer
        self.create_timer(0.04, self.read_serial)  # 25 Hz

        self.get_logger().info(f"IMU Serial Node started on {port} @ {baud}.")

    def read_serial(self):
        line = self.ser.readline().decode('utf-8').strip()
        if not line:
            return

        try:
            # Parse: ACC:x,y,z;GYR:x,y,z;TEMP:t
            parts = line.split(';')
            accel = [float(x) for x in parts[0].replace("ACC:", "").split(',')]
            gyro  = [float(x) for x in parts[1].replace("GYR:", "").split(',')]
            temp  = float(parts[2].replace("TEMP:", ""))

            # Orientation estimate from accel
            accel_vec = np.array(accel)
            ref = np.array([0, 0, 1])
            acceln = accel_vec / np.linalg.norm(accel_vec)
            axis = np.cross(acceln, ref)
            angle = np.arccos(np.clip(np.dot(acceln, ref), -1.0, 1.0))
            orientation = quaternion_about_axis(angle, axis)  # returns (x, y, z, w)

            # Publish IMU
            imu_msg = Imu()
            imu_msg.header.stamp = self.get_clock().now().to_msg()
            imu_msg.header.frame_id = self.IMU_FRAME

            imu_msg.linear_acceleration.x = accel[0]
            imu_msg.linear_acceleration.y = accel[1]
            imu_msg.linear_acceleration.z = accel[2]

            imu_msg.angular_velocity.x = gyro[0]
            imu_msg.angular_velocity.y = gyro[1]
            imu_msg.angular_velocity.z = gyro[2]

            imu_msg.orientation.x = orientation[0]
            imu_msg.orientation.y = orientation[1]
            imu_msg.orientation.z = orientation[2]
            imu_msg.orientation.w = orientation[3]

            self.imu_pub.publish(imu_msg)

            # Publish Temp
            temp_msg = Temperature()
            temp_msg.header.stamp = imu_msg.header.stamp
            temp_msg.header.frame_id = self.IMU_FRAME
            temp_msg.temperature = temp
            self.temp_pub.publish(temp_msg)

        except Exception as e:
            self.get_logger().warning(f"Parse error: {e}, line={line}")


def main(args=None):
    rclpy.init(args=args)
    node = IMUSerialNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
