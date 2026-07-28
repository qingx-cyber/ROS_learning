from rclpy.node import Node

from piper_pick_place.poses import HOME_POSE, PRE_GRASP_POSE, GRASP_POSE, PLACE_POSE
from piper_pick_place.gripper_executor import GripperExecutor
from piper_pick_place.grasp_attach_client import GraspAttachClient
from piper_pick_place.robot_commander import RobotCommander


class TaskManager(Node):
    def __init__(
        self,
        robot: RobotCommander,
        gripper: GripperExecutor,
        grasp_attach: GraspAttachClient = None,
    ):
        super().__init__('task_manager')
        self.robot = robot
        self.gripper = gripper
        self.grasp_attach = grasp_attach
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
        if self.grasp_attach is not None:
            if not self.grasp_attach.attach_cube():
                raise RuntimeError('Attach cube failed; aborting lift.')

        # 6. 抬起到预抓取点（作为lift）
        self.robot.move_pose(PRE_GRASP_POSE)

        # 7. 移动到放置点
        self.robot.move_pose(PLACE_POSE)

        # 8. 解除仿真抓取约束
        if self.grasp_attach is not None:
            if not self.grasp_attach.detach_cube():
                raise RuntimeError('Detach cube failed; aborting gripper open.')

        # 9. 松开
        self.gripper.open()

        # 10. 回零
        self.robot.move_pose(HOME_POSE)

        # 11. 闭合夹爪
        self.gripper.all_close()

        self.get_logger().info('=== Pick & place completed ===')
