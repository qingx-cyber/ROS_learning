#!/usr/bin/env python3
import rclpy

from piper_pick_place.task_manager import TaskManager
from piper_pick_place.robot_commander import RobotCommander
from piper_pick_place.gripper_executor import GripperExecutor
from piper_pick_place.grasp_attach_client import GraspAttachClient


def main():
    rclpy.init()

    robot = RobotCommander()

    task_node = TaskManager(
        robot=robot,
        gripper=None,
        grasp_attach=None,
    )

    task_node.gripper = GripperExecutor(task_node)
    task_node.grasp_attach = GraspAttachClient(task_node)

    try:
        task_node.run_pick_and_place()

    finally:
        task_node.destroy_node()
        robot.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
