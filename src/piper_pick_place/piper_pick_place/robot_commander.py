#delete this file
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from moveit_commander import MoveGroupCommander #no this API

class RobotCommander(Node):
    def __init__(self):
        super().__init__('robot_commander')
        self.move_group = MoveGroupCommander(
            'arm',
            robot_description = 'robot_description',
            ns=''
        )
        self.get_logger().info('RobotCommander initialized.')

    def move_to_pose(self,pose):
        #移动机械臂到目标位姿，返回 True/False
        self.get_logger().info(f'Moving to pose: x={pose.position.x:.3f}, y={pose.position.y:.3f}, z={pose.position.z:.3f}')

        self.move_group.set_pose_target(pose)
        success = self.move_group.go(wait=True)
        self.move_group.stop()
        self.move_group.clear_pose_targets()
        if success:
            self.get_logger().info('Move Succeeded.')
        else:
            self.get_logger().error('Move failed')
        return success