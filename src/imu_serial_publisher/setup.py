from setuptools import setup

package_name = 'imu_serial_publisher'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='andeptrai',
    maintainer_email='nguyenvinhan112002@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'imu_serial_node = imu_serial_publisher.imu_serial_node:main',
            'tf_broadcast_imu = imu_serial_publisher.tf_broadcast_imu:main',
        ],
    },
)
