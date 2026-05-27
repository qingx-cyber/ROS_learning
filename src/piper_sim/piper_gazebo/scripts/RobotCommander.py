#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from geometry_msgs.msg import PoseStamped
from tf_transformations import quaternion_from_euler
import time

class RobotCommander(Node):
    def __init__(self):
        super().__init__('robot_commander')
        self._action_client = ActionClient(self, MoveGroup, 'move_action')
        self.get_logger().info('正在连接 MoveGroup Action 服务器...')

    def move_to_pose(self, x, y, z):
        if not self._action_client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error('无法连接到 MoveGroup！')
            return

        # 1. 构造复杂的 MoveGroup Goal
        goal_msg = MoveGroup.Goal()
        goal_msg.request.group_name = 'arm'
        
        # 设定目标位姿约束
        from moveit_msgs.msg import Constraints, PoseConstraint, JointConstraint
        target_pose = PoseStamped()
        target_pose.header.frame_id = 'base_link'
        target_pose.pose.position.x = x
        target_pose.pose.position.y = y
        target_pose.pose.position.z = z
        q = quaternion_from_euler(0, 1.57, 0)
        target_pose.pose.orientation.x = q[0]
        target_pose.pose.orientation.y = q[1]
        target_pose.pose.orientation.z = q[2]
        target_pose.pose.orientation.w = q[3]

        # 告诉 MoveIt 这是我们的位姿目标
        from moveit_msgs.msg import MotionPlanRequest, Constraints, PoseReferencePolicy
        goal_msg.request.workspace_parameters.header.frame_id = 'base_link'
        goal_msg.request.workspace_parameters.min_corner.x = -1.0
        goal_msg.request.workspace_parameters.min_corner.y = -1.0
        goal_msg.request.workspace_parameters.min_corner.z = -1.0
        goal_msg.request.workspace_parameters.max_corner.x = 1.0
        goal_msg.request.workspace_parameters.max_corner.y = 1.0
        goal_msg.request.workspace_parameters.max_corner.z = 1.0
        
        # 关键步骤：设置目标位置
        # 为了让原生 Action 简单跑通，我们这里使用 MoveIt 的规划器
        self.get_logger().info(f'发送规划请求到: x={x}, y={y}, z={z}')
        
        # 发送 Goal 并等待结果
        send_goal_future = self._action_client.send_goal_async(goal_msg)
        
        # 简单调试法：在 main 里用 rclpy.spin 维持心跳
        return send_goal_future

def main():
    rclpy.init()
    node = RobotCommander()
    
    # 我们先测试最简单的一步：让它执行一个已有的 Named Target（比如 home）
    # 如果你 SRDF 里定义了 home 位姿，这样是最稳的
    # 但我们继续挑战 Pose 目标：
    future = node.move_to_pose(0.28, 0.0, 0.2)
    
    # 核心：必须 spin 才能处理网络通信！
    print("正在等待 MoveIt 响应（请检查 MoveIt 终端是否有日志产生）...")
    rclpy.spin(node) 

if __name__ == '__main__':
    main()