#!/usr/bin/env python3
import rclpy
from rclpy.node import Node 
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class PiperActionClient(Node):
    def __init__(self):
        super().__init__('piper_action_client')

        self._action_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )
    
    def send_goal(self, positions):
        self.get_logger().info('等待 Action Server...')
        self._action_client.wait_for_server()

        goal_msg = FollowJointTrajectory.Goal()

        goal_msg.trajectory.joint_names = [
            'joint1', 'joint2', 'joint3',
            'joint4', 'joint5', 'joint6'
        ]
        
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=3, nanosec=0)
        
        goal_msg.trajectory.points = [point]

        self.get_logger().info('发送轨迹目标...')

        # ⭐ 关键：保存 future
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)

        # ⭐ 注册 callback
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    # ✅ 是否被接受
    def goal_response_callback(self, future):
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().info('❌ Goal 被拒绝')
            return

        self.get_logger().info('✅ Goal 被接受')

        # 请求结果
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    # ✅ 最终执行结果
    def get_result_callback(self, future):
        result = future.result().result
        status = future.result().status

        if status == 4:
            self.get_logger().info('🎉 执行成功！')
        else:
            self.get_logger().info(f'⚠️ 执行失败，status={status}')

        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)

    action_client = PiperActionClient()

    target_positions = [0.0, 0.2, 0.0, 0.04, 0.13, -0.04]
    action_client.send_goal(target_positions)

    rclpy.spin(action_client)


if __name__ == '__main__':
    main()