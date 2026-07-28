import rclpy
from rclpy.node import Node

from piper_pick_place.gripper_executor import GripperExecutor


class GripperTester(Node):

    def __init__(self):
        super().__init__('gripper_tester')

        self.gripper = GripperExecutor(self)


def main():

    rclpy.init()

    tester = GripperTester()

    input("Press Enter: open")

    tester.gripper.open()

    input("Press Enter: close")

    tester.gripper.close()

    input("Press Enter: all close")

    tester.gripper.all_close()

    tester.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()