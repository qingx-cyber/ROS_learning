#!/usr/bin/env python3
import rclpy
from piper_pick_place.task_manager import TaskManager

def main():
    rclpy.init()
    node = TaskManager()
    node.run_pick_and_place()
    rclpy.shutdown()

if __name__ == '__main__':
    main()