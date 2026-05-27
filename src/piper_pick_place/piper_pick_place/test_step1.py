#delete this file
import rclpy
from geometry_msgs.msg import Pose 
from piper_pick_place.robot_commander import RobotCommander

def main():
    rclpy.init()
    robot = RobotCommander()
    target = Pose()

    #just for test, not real position
    target.position.x = 0.30   # cube 的位置 x
    target.position.y = 0.0
    target.position.z = 0.25   # 在 cube 上方
    target.orientation.x = 0.0
    target.orientation.y = 1.0
    target.orientation.z = 0.0
    target.orientation.w = 0.0

    robot.move_to_pose(target)

    robot.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
