from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
import rclpy
from rclpy.duration import Duration as RclpyDuration
from rclpy.action import ActionClient
from action_msgs.msg import GoalStatus


class GripperExecutor:
    def __init__(self, node: rclpy.node.Node):
        self.node = node
        self.client = ActionClient(
            node,
            FollowJointTrajectory,
            '/gripper_controller/follow_joint_trajectory',
        )
        self.joint_names = ['joint7']
        node.get_logger().info('GripperExecutor: waiting for server...')
        self.client.wait_for_server()
        node.get_logger().info('GripperExecutor: server connected.')

    def move_to(self, positions, sec=1):
        if len(positions) != len(self.joint_names):
            self.node.get_logger().error(
                'GripperExecutor: positions length does not match joint_names'
            )
            return False

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = RclpyDuration(seconds=float(sec)).to_msg()
        goal.trajectory.points = [point]

        self.node.get_logger().info(f'Gripper moving to: {positions}')
        future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self.node, future)

        goal_handle = future.result()
        if goal_handle is None or not goal_handle.accepted:
            self.node.get_logger().error('Gripper goal rejected')
            return False
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self.node, result_future)

        response = result_future.result()
        if response is None:
            self.node.get_logger().error('Gripper move: no result received')
            return False

        if response.status != GoalStatus.STATUS_SUCCEEDED:
            self.node.get_logger().error(f'Gripper move failed, status: {response.status}')
            return False

        self.node.get_logger().info('Gripper move complete.')
        return True

    def open(self):
        return self.move_to([0.035], sec=1)

    def close(self):
        return self.move_to([0.016], sec=1.5)

    def all_close(self):
        return self.move_to([0.0], sec=1)
