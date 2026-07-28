#!/usr/bin/env python3
from geometry_msgs.msg import Pose
import time
import rclpy

from rclpy.node import Node

from piper_pick_place.robot_commander import RobotCommander
from piper_pick_place.gripper_executor import GripperExecutor
from piper_pick_place.poses import _make_pose


# 你的当前抓取姿态
GRASP_POSE = _make_pose(
    0.29,
    0.0,
    0.15,
    -0.002,
    1.000,
    0.003,
    0.009
)
PRE_GRASP_POSE = _make_pose(
    0.29,
    0.0,
    0.218,
    -0.002,
    1.000,
    0.003,
    0.009
)


class GraspFrictionTest(Node):

    def __init__(self):
        super().__init__('grasp_friction_test')

        self.robot = RobotCommander()
        self.gripper = GripperExecutor(self)

        self.get_logger().info(
            "Grasp friction test initialized"
        )


    def run(self):

        self.get_logger().info(
            "=== Move to grasp pose ==="
        )

        # 1. 到抓取位置
        self.robot.move_pose(PRE_GRASP_POSE)


        # 2. 打开夹爪
        self.get_logger().info(
            "Opening gripper"
        )

        self.gripper.open()

        self.robot.move_pose(GRASP_POSE)

        time.sleep(1)


        # 3. 闭合
        self.get_logger().info(
            "Closing gripper"
        )

        self.gripper.close()


        # 等待夹紧稳定
        self.get_logger().info(
            "Waiting for grasp stabilization..."
        )

        time.sleep(3)


        # 4. 沿X方向移动5cm
        self.get_logger().info(
            "Moving horizontally +X 5cm"
        )

        test_pose = _make_pose(
            0.34,      # x + 5cm
            0.0,
            0.15,
            -0.002,
            1.000,
            0.003,
            0.009
        )


        self.robot.move_pose(test_pose)


        self.get_logger().info(
            "=== Test finished ==="
        )



def main():

    rclpy.init()

    node = GraspFrictionTest()

    try:
        node.run()

    finally:
        node.destroy_node()
        rclpy.shutdown()



if __name__ == '__main__':
    main()