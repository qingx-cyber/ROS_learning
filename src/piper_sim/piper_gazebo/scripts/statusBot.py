#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class PickPlaceTask(Node):
    def __init__(self):
        super().__init__('pick_place_task')

        self.arm_client = ActionClient(self,FollowJointTrajectory,'/arm_controller/follow_joint_trajectory')
        self.gripper_client = ActionClient(self, FollowJointTrajectory, '/gripper_controller/follow_joint_trajectory')

        self.sequence = [
            {'target': 'arm',     'pos': [0.0, 0.2, 0.0, 0.0, 0.0, 0.0], 'msg': '1. 移动到物体上方'},
            {'target': 'gripper', 'pos': [0.03],                         'msg': '2. 张开夹爪'},
            {'target': 'arm',     'pos': [0.0, 0.4, -0.2, 0.0, 0.0, 0.0], 'msg': '3. 下降抓取'},
            {'target': 'gripper', 'pos': [0.0],                          'msg': '4. 闭合抓取'},
            {'target': 'arm',     'pos': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 'msg': '5. 提起到安全位'},
            {'target': 'arm',     'pos': [-1.5, 0.2, 0.0, 0.0, 0.0, 0.0], 'msg': '6. 移动到筐上方'},
            {'target': 'gripper', 'pos': [0.03],                         'msg': '7. 松开物体'}
        ]
        self.current_step = 0
        self.arm_joints = ['joint1','joint2','joint3','joint4','joint5','joint6']
        self.gripper_joints = ['joint7']

        self.get_logger().info('等待 arm controller...')
        self.arm_client.wait_for_server()
        self.get_logger().info('等待 gripper controller...')
        self.gripper_client.wait_for_server()
        self.get_logger().info('所有 Action Server 已就绪')

    def execute_task(self):
        if self.current_step >= len(self.sequence):
            self.get_logger().info('完成所有任务！')
            return
        
        task = self.sequence[self.current_step]
        self.get_logger().info(f"正在执行：{task['msg']}")
        self.get_logger().info(f"[Step {self.current_step}] target={task['target']} pos={task['pos']}")

        client = self.arm_client if task['target']=='arm' else self.gripper_client
        names = self.arm_joints if task['target'] == 'arm' else self.gripper_joints

        self.send_action_goal(client, names, task['pos'])

    def send_action_goal(self, client, names, positions):
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory.joint_names = names

        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec = 3, nanosec=0)

        goal_msg.trajectory.points = [point]
        
        future = client.send_goal_async(goal_msg)
        future.add_done_callback(self.goal_response_callback)
    
    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal被拒绝，跳过')
            self.current_step += 1
            self.execute_task()
            return
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        status = future.result().status
        self.get_logger().info(f'执行完成，status={status}')

        self.current_step += 1
        self.execute_task()

def main():
    rclpy.init()
    node = PickPlaceTask()
    node.execute_task()
    rclpy.spin(node)
if __name__ == '__main__':
    main()
