import rclpy
from rclpy.node import Node
from piper_pick_place.poses import HOME, PRE_GRASP, GRASP, PLACE
from piper_pick_place.arm_executor import ArmExecutor
from piper_pick_place.gripper_executor import GripperExecutor
import time
class TaskManager(Node):
    def __init__(self):
        super().__init__('task_manager')
        self.arm = ArmExecutor(self)
        self.gripper = GripperExecutor(self)
        self.get_logger().info('TaskManager initialized.')

    def run_pick_and_place(self):
        self.get_logger().info('=== Starting pick & place ===')

        # 1. 回零
        self.arm.move_to(HOME)

        # 2. 移动到预抓取点
        self.arm.move_to(PRE_GRASP)

        # 3. 开爪
        self.gripper.open()

        # 4. 移动到抓取点
        self.arm.move_to(GRASP)

        # 5. 闭合夹爪
        self.gripper.close()
        time.sleep(2.0)

        # 6. 抬起到预抓取点（作为lift）
        self.arm.move_to(PRE_GRASP,sec=10)

        # 7. 移动到放置点
        self.arm.move_to(PLACE)

        # 8. 松开
        self.gripper.open()

        # 9. 回零
        self.arm.move_to(HOME)

        # 10. 闭合夹爪
        self.gripper.all_close()

        self.get_logger().info('=== Pick & place completed ===')