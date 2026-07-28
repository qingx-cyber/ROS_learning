from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
import rclpy
from rclpy.duration import Duration as RclpyDuration
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient


class ArmExecutor:
    def __init__(self, node: rclpy.node.Node):
        self.node = node
        self.client = ActionClient(
            node,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory',
        )
        self.joint_names = ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6']
        node.get_logger().info('ArmExecutor: waiting for server...')
        if not self.client.wait_for_server(timeout_sec=5.0):
            node.get_logger().error('ArmExecutor: action server not available')
        else:
            node.get_logger().info('ArmExecutor: server connected.')

    def move_to(self, positions, sec=3):
        if len(positions) != len(self.joint_names):
            self.node.get_logger().error(
                'ArmExecutor: positions length does not match joint_names'
            )
            return False
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = positions
        # use rclpy Duration to support fractional seconds and convert to msg
        point.time_from_start = RclpyDuration(seconds=float(sec)).to_msg()
        goal.trajectory.points = [point]

        self.node.get_logger().info(
            f'Arm moving to: {[round(p, 3) for p in positions]}'
        )
        future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self.node, future)

        goal_handle = future.result()
        if goal_handle is None or not goal_handle.accepted:
            self.node.get_logger().error('Arm goal rejected')
            return False

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self.node, result_future)
        response = result_future.result()
        if response is None:
            self.node.get_logger().error('Arm move: no result received')
            return False

        if response.status != GoalStatus.STATUS_SUCCEEDED:
            self.node.get_logger().error(f'Arm move failed, status: {response.status}')
            return False

        self.node.get_logger().info('Arm move complete.')
        return True
