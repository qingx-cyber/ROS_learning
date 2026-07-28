from geometry_msgs.msg import Pose


def _make_pose(x, y, z, qx, qy, qz, qw):
    pose = Pose()
    pose.position.x = x
    pose.position.y = y
    pose.position.z = z
    pose.orientation.x = qx
    pose.orientation.y = qy
    pose.orientation.z = qz
    pose.orientation.w = qw
    return pose


HOME_POSE = _make_pose(0.056, 0.0, 0.201, -0.002, 0.725, 0.002, 0.689)
PRE_GRASP_POSE = _make_pose(0.301, 0.001, 0.218, -0.002, 1.000, 0.003, 0.009)
LIFT_POSE = _make_pose(0.301, 0.0, 0.25, 0.0, 1.0, 0.0, 0.0)
GRASP_POSE = _make_pose(0.305, 0.001, 0.15, -0.002, 1.000, 0.003, 0.009)
PLACE_POSE = _make_pose(0.0, -0.15, 0.20, 0.0, 1.0, 0.0, 0.0)
