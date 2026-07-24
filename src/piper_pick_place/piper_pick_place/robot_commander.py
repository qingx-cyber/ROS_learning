import time

import rclpy
from geometry_msgs.msg import Pose
from rclpy.duration import Duration
from rclpy.time import Time
from tf2_ros import TransformException

from piper_pick_place.move_to_pose import PiperMoveGroupClient


class RobotCommander:
    def __init__(self):
        self._client = PiperMoveGroupClient()
        self._servers_ready = False
        self._client.get_logger().info("RobotCommander initialized.")

    def move_pose(self, pose: Pose):
        if not self._servers_ready:
            self._servers_ready = self._client.wait_for_servers()
        if not self._servers_ready:
            return False

        self._client.set_pose_target(pose)
        trajectory = self._client.plan()
        if trajectory is None:
            return False
        return self._client.execute(trajectory)

    def move_to_pose(self, pose: Pose):
        return self.move_pose(pose)

    def current_pose(self):
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            rclpy.spin_once(self._client, timeout_sec=0.1)
            if self._client.tf_buffer.can_transform(
                self._client.frame_id,
                self._client.end_effector_link,
                Time(),
                timeout=Duration(seconds=0.0),
            ):
                break

        try:
            transform = self._client.tf_buffer.lookup_transform(
                self._client.frame_id,
                self._client.end_effector_link,
                Time(),
                timeout=Duration(seconds=0.1),
            )
        except TransformException as exc:
            self._client.get_logger().error(
                f"Could not read current {self._client.end_effector_link} pose: {exc}"
            )
            return None

        pose = Pose()
        pose.position.x = transform.transform.translation.x
        pose.position.y = transform.transform.translation.y
        pose.position.z = transform.transform.translation.z
        pose.orientation = transform.transform.rotation
        return pose

    def stop(self):
        self._client.get_logger().warn(
            "stop() is not implemented yet because RobotCommander does not retain active goal handles."
        )
        return False

    def destroy_node(self):
        self._client.destroy_node()
