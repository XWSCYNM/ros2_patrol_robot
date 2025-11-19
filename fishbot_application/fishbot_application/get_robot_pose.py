import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener, Buffer   # 坐标监听器
from tf_transformations import euler_from_quaternion    # 四元数转欧拉角


class TFListener(Node):
    """获取机器人实时位置"""
    def __init__(self):
        super().__init__('tf2_listener')
        self.buffer = Buffer() # 创建一个TF缓冲区,存储来自 TF 广播器发布的所有坐标变换信息。
        self.listener = TransformListener(self.buffer, self) # 创建一个 TF 监听器,订阅 TF 主题 (通常是 /tf 和 /tf_static)，并将接收到的数据填充到上面创建的 buffer 中
        self.timer = self.create_timer(1, self.get_transform)

    def get_transform(self):
        # 实时查询坐标关系
        try:
            # 从 buffer 中查询指定的坐标变换
            tf = self.buffer.lookup_transform('map', 'base_footprint', 
                                              rclpy.time.Time(seconds=0), rclpy.time.Duration(seconds=1))

            # 提取变换信息,transform 字段包含了我们需要的平移和旋转信息,四元数转换为欧拉角
            transform = tf.transform
            rotation_euler = euler_from_quaternion([
                transform.rotation.x,
                transform.rotation.y,
                transform.rotation.z,
                transform.rotation.w
            ])
            self.get_logger().info(
                f'平移:{transform.translation},旋转四元数:{transform.rotation}:旋转欧拉角:{rotation_euler}')
        except Exception as e:
            self.get_logger().warn(f'不能够获取坐标变换，原因: {str(e)}')


def main():
    rclpy.init()
    node = TFListener()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()
