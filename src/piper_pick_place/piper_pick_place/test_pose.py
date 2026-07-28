#仅用作测试脚本

import rclpy
import time 
from rclpy.node import Node

from piper_pick_place.robot_commander import RobotCommander
from piper_pick_place.poses import (HOME_POSE, PRE_GRASP_POSE, LIFT_POSE,  GRASP_POSE, PLACE_POSE)

class PoseTester(Node):
    def __init__(self):
        super().__init__('pose_tester')
        self.robot = RobotCommander()
        self.test_list = [("HOME_POSE", HOME_POSE), ("PRE_GRASP_POSE", PRE_GRASP_POSE),("GRASP_POSE", GRASP_POSE),  ("LIFT_POSE", LIFT_POSE), ("PLACE_POSE", PLACE_POSE)]

    def run(self):
        for pose_name, pose in self.test_list:
            self.get_logger().info(f"Moving to {pose_name}...")
            success = self.robot.move_pose(pose)
            if success:
                self.get_logger().info(f"Successfully moved to {pose_name}.")
            else:
                self.get_logger().error(f"Failed to move to {pose_name}.")
                break
            time.sleep(10)

def main():
    rclpy.init()
    pose_tester = PoseTester()
    
    pose_tester.run()

    pose_tester.destroy_node()
    rclpy.shutdown()
if __name__ == '__main__':
    main()

