import argparse
import sys
import time

import rclpy
from rclpy.duration import Duration
from rclpy.time import Time
from rclpy.utilities import remove_ros_args
from geometry_msgs.msg import Pose
from moveit_msgs.action import ExecuteTrajectory, MoveGroup
from moveit_msgs.msg import (
    Constraints,
    MoveItErrorCodes,
    OrientationConstraint,
    PositionConstraint,
)
from rclpy.action import ActionClient
from rclpy.node import Node
from shape_msgs.msg import SolidPrimitive
from tf2_ros import Buffer, TransformException, TransformListener


GRIPPER_DOWN_ORIENTATION = (-0.004, 1.000, 0.000, 0.002)


class PiperMoveGroupClient(Node):
    def __init__(self):
        super().__init__("piper_move_to_pose")
        self.move_group_client = ActionClient(self, MoveGroup, "/move_action")
        self.execute_client = ActionClient(
            self, ExecuteTrajectory, "/execute_trajectory"
        )
        self.group_name = "arm"
        self.frame_id = "base_link"
        self.end_effector_link = "link6"
        self.pose_target = None
        self.position_only = False
        self.position_tolerance = 0.01
        self.orientation_tolerance = 0.1
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

    def wait_for_servers(self, wait_for_execute=True):
        self.get_logger().info("Waiting for MoveIt action servers...")
        if not self.move_group_client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error("MoveGroup action server /move_action not available")
            return False
        if not wait_for_execute:
            self.get_logger().info("MoveIt planning action server connected.")
            return True
        if not self.execute_client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error(
                "ExecuteTrajectory action server /execute_trajectory not available"
            )
            return False
        self.get_logger().info("MoveIt action servers connected.")
        return True

    def set_pose_target(self, pose: Pose):
        self.pose_target = pose
        self.get_logger().info(
            "Pose target set: "
            f"x={pose.position.x:.3f}, y={pose.position.y:.3f}, z={pose.position.z:.3f}, "
            f"qx={pose.orientation.x:.3f}, qy={pose.orientation.y:.3f}, "
            f"qz={pose.orientation.z:.3f}, qw={pose.orientation.w:.3f}"
        )

    def set_position_only(self, position_only: bool):
        self.position_only = position_only
        if position_only:
            self.get_logger().info("Using position-only goal constraint.")

    def use_current_orientation(self, pose: Pose):
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
            if self.tf_buffer.can_transform(
                self.frame_id,
                self.end_effector_link,
                Time(),
                timeout=Duration(seconds=0.0),
            ):
                break

        try:
            transform = self.tf_buffer.lookup_transform(
                self.frame_id,
                self.end_effector_link,
                Time(),
                timeout=Duration(seconds=0.1),
            )
        except TransformException as exc:
            self.get_logger().error(
                f"Could not read current {self.end_effector_link} orientation: {exc}"
            )
            return False

        pose.orientation = transform.transform.rotation
        self.get_logger().info(
            "Using current link orientation: "
            f"qx={pose.orientation.x:.3f}, qy={pose.orientation.y:.3f}, "
            f"qz={pose.orientation.z:.3f}, qw={pose.orientation.w:.3f}"
        )
        return True

    def use_gripper_down_orientation(self, pose: Pose):
        (
            pose.orientation.x,
            pose.orientation.y,
            pose.orientation.z,
            pose.orientation.w,
        ) = GRIPPER_DOWN_ORIENTATION
        self.get_logger().info(
            "Using gripper-down orientation: "
            f"qx={pose.orientation.x:.3f}, qy={pose.orientation.y:.3f}, "
            f"qz={pose.orientation.z:.3f}, qw={pose.orientation.w:.3f}"
        )

    def plan(self):
        if self.pose_target is None:
            self.get_logger().error("No pose target set.")
            return None

        goal = MoveGroup.Goal()
        goal.request.group_name = self.group_name
        goal.request.num_planning_attempts = 10
        goal.request.allowed_planning_time = 5.0
        goal.request.max_velocity_scaling_factor = 0.3
        goal.request.max_acceleration_scaling_factor = 0.3
        goal.request.start_state.is_diff = True
        goal.request.goal_constraints = [self._make_pose_constraints(self.pose_target)]
        goal.planning_options.plan_only = True
        goal.planning_options.planning_scene_diff.is_diff = True

        self.get_logger().info("Planning to pose target...")
        future = self.move_group_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        if goal_handle is None or not goal_handle.accepted:
            self.get_logger().error("MoveGroup planning goal rejected.")
            return None

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        result = result_future.result()
        if result is None:
            self.get_logger().error("MoveGroup returned no planning result.")
            return None

        move_group_result = result.result
        if move_group_result.error_code.val != MoveItErrorCodes.SUCCESS:
            self.get_logger().error(
                f"Planning failed, MoveIt error code: {move_group_result.error_code.val}"
            )
            return None

        point_count = len(move_group_result.planned_trajectory.joint_trajectory.points)
        self.get_logger().info(f"Planning succeeded, trajectory points: {point_count}")
        return move_group_result.planned_trajectory

    def execute(self, trajectory):
        goal = ExecuteTrajectory.Goal()
        goal.trajectory = trajectory

        self.get_logger().info("Executing planned trajectory...")
        future = self.execute_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        if goal_handle is None or not goal_handle.accepted:
            self.get_logger().error("ExecuteTrajectory goal rejected.")
            return False

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        result = result_future.result()
        if result is None:
            self.get_logger().error("ExecuteTrajectory returned no result.")
            return False

        error_code = result.result.error_code.val
        if error_code != MoveItErrorCodes.SUCCESS:
            self.get_logger().error(f"Execution failed, MoveIt error code: {error_code}")
            return False

        self.get_logger().info("Execution succeeded.")
        return True

    def _make_pose_constraints(self, pose: Pose):
        constraints = Constraints()
        constraints.name = "pose_target"

        sphere = SolidPrimitive()
        sphere.type = SolidPrimitive.SPHERE
        sphere.dimensions = [self.position_tolerance]

        position_constraint = PositionConstraint()
        position_constraint.header.frame_id = self.frame_id
        position_constraint.link_name = self.end_effector_link
        position_constraint.constraint_region.primitives = [sphere]
        position_constraint.constraint_region.primitive_poses = [pose]
        position_constraint.weight = 1.0

        constraints.position_constraints = [position_constraint]
        if not self.position_only:
            orientation_constraint = OrientationConstraint()
            orientation_constraint.header.frame_id = self.frame_id
            orientation_constraint.link_name = self.end_effector_link
            orientation_constraint.orientation = pose.orientation
            orientation_constraint.absolute_x_axis_tolerance = self.orientation_tolerance
            orientation_constraint.absolute_y_axis_tolerance = self.orientation_tolerance
            orientation_constraint.absolute_z_axis_tolerance = self.orientation_tolerance
            orientation_constraint.weight = 1.0

            constraints.orientation_constraints = [orientation_constraint]
        return constraints


def make_pose(args):
    pose = Pose()
    pose.position.x = args.x
    pose.position.y = args.y
    pose.position.z = args.z
    pose.orientation.x = args.qx
    pose.orientation.y = args.qy
    pose.orientation.z = args.qz
    pose.orientation.w = args.qw
    return pose


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--x", type=float, default=0.25)
    parser.add_argument("--y", type=float, default=0.0)
    parser.add_argument("--z", type=float, default=0.25)
    parser.add_argument("--qx", type=float, default=0.0)
    parser.add_argument("--qy", type=float, default=0.0)
    parser.add_argument("--qz", type=float, default=0.0)
    parser.add_argument("--qw", type=float, default=1.0)
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--position-only", action="store_true")
    parser.add_argument("--use-current-orientation", action="store_true")
    parser.add_argument("--gripper-down", action="store_true")
    args, _ = parser.parse_known_args(remove_ros_args(sys.argv)[1:])
    return args


def main():
    args = parse_args()
    rclpy.init()
    node = PiperMoveGroupClient()

    try:
        if not node.wait_for_servers(wait_for_execute=not args.plan_only):
            return
        node.set_position_only(args.position_only)
        pose = make_pose(args)
        if args.gripper_down:
            if args.use_current_orientation:
                node.get_logger().warn(
                    "--gripper-down overrides --use-current-orientation"
                )
            node.use_gripper_down_orientation(pose)
        elif args.use_current_orientation and not node.use_current_orientation(pose):
            return
        node.set_pose_target(pose)
        trajectory = node.plan()
        if trajectory is None or args.plan_only:
            return
        node.execute(trajectory)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
