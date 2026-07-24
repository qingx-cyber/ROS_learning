import time

from rclpy.node import Node

from piper_pick_place.poses import HOME_POSE, PRE_GRASP_POSE, GRASP_POSE, PLACE_POSE
from piper_pick_place.gripper_executor import GripperExecutor
from piper_pick_place.robot_commander import RobotCommander


class TaskManager(Node):
    def __init__(self, robot: RobotCommander, gripper: GripperExecutor):
        super().__init__('task_manager')
        self.robot = robot
        self.gripper = gripper
        self.get_logger().info('TaskManager initialized.')

    def run_pick_and_place(self):
        self.get_logger().info('=== Starting pick & place ===')

        # 1. 回零
        self.robot.move_pose(HOME_POSE)

        # 2. 移动到预抓取点
        self.robot.move_pose(PRE_GRASP_POSE)

        # 3. 开爪
        self.gripper.open()

        # 4. 移动到抓取点
        self.robot.move_pose(GRASP_POSE)

        # 5. 闭合夹爪
        self.gripper.close()
        time.sleep(2.0)

        # 6. 抬起到预抓取点（作为lift）
        self.robot.move_pose(PRE_GRASP_POSE)

        # 7. 移动到放置点
        self.robot.move_pose(PLACE_POSE)

        # 8. 松开
        self.gripper.open()

        # 9. 回零
        self.robot.move_pose(HOME_POSE)

        # 10. 闭合夹爪
        self.gripper.all_close()

        self.get_logger().info('=== Pick & place completed ===')
