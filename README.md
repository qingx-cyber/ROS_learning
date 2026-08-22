# Piper Pick and Place

基于 AgileX Piper ROS / MoveIt / Gazebo 的机械臂抓取放置任务开发项目。

本仓库包含 Piper ROS 上游开源基础代码，以及本人开发的抓取放置任务包。当前主页 README 只介绍本人开发和集成的部分；上游项目原始说明已归档到 `docs/`。

## 项目范围

| 类型 | 路径 | 说明 |
|---|---|---|
| 自研开发 | `src/piper_pick_place` | 抓取放置任务编排、MoveIt 位姿执行、夹爪控制、Gazebo 抓取约束服务调用 |
| 上游开源 | `src/piper` | Piper 机械臂 ROS 2 驱动相关代码 |
| 上游开源 | `src/piper_description` | 机器人模型、URDF/Xacro、RViz 配置 |
| 上游开源 | `src/piper_moveit` | MoveIt 配置包 |
| 上游开源 | `src/piper_sim` | Gazebo / MuJoCo 仿真相关代码 |
| 上游开源 | `src/piper_msgs` | Piper 相关消息定义 |

## 自研功能

- 使用 MoveIt 对 Piper 机械臂末端目标位姿进行规划与执行。
- 使用 `FollowJointTrajectory` action 控制夹爪开合。
- 通过 Gazebo attach/detach service 模拟夹爪抓住和释放物体。
- 将回零、预抓取、抓取、抬升、放置、释放等步骤封装为完整 pick-and-place 流程。
- 提供单独测试节点，便于验证位姿运动、夹爪动作和 Gazebo 抓取约束。

## 自研包结构

| 文件 | 作用 |
|---|---|
| `src/piper_pick_place/piper_pick_place/main_task.py` | 主任务入口，组装任务管理器、机器人控制器、夹爪控制器和 Gazebo 抓取服务客户端 |
| `src/piper_pick_place/piper_pick_place/task_manager.py` | 顺序编排完整 pick-and-place 流程 |
| `src/piper_pick_place/piper_pick_place/robot_commander.py` | 对 MoveIt 位姿运动接口做任务层封装 |
| `src/piper_pick_place/piper_pick_place/move_to_pose.py` | MoveIt 规划和执行相关客户端逻辑 |
| `src/piper_pick_place/piper_pick_place/gripper_executor.py` | 夹爪 `FollowJointTrajectory` action 控制 |
| `src/piper_pick_place/piper_pick_place/grasp_attach_client.py` | Gazebo attach/detach service 客户端 |
| `src/piper_pick_place/piper_pick_place/poses.py` | HOME、预抓取、抓取、放置等预设位姿 |

更详细的包说明见 [src/piper_pick_place/README.md](src/piper_pick_place/README.md)。

## 环境

- Ubuntu 22.04
- ROS 2 Humble
- Python 3.10+
- MoveIt 2
- Gazebo
- Piper ROS 上游基础包

依赖安装、CAN 配置、仿真和 MoveIt 启动方式请参考上游原始文档。

## 构建

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select piper_pick_place
source install/setup.bash
```

如果是首次构建整个工作空间，建议先构建所有依赖包：

```bash
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

## 运行主任务

在 Gazebo、控制器、MoveIt 和 attach/detach service 已经正常启动后运行：

```bash
ros2 run piper_pick_place main_task
```

主流程会按以下顺序执行：

1. 回到 HOME 位姿
2. 移动到预抓取位姿
3. 打开夹爪
4. 移动到抓取位姿
5. 闭合夹爪并在 Gazebo 中 attach 物体
6. 抬升到预抓取位姿
7. 移动到放置位姿
8. detach 物体
9. 打开夹爪
10. 回到 HOME 位姿
11. 完全闭合夹爪

## 常用测试节点

```bash
ros2 run piper_pick_place test_pose
ros2 run piper_pick_place test_gripper
ros2 run piper_pick_place test_grasp_friction
ros2 run piper_pick_place move_to_pose
```

## 当前限制

- 抓取和放置位姿目前写在 `poses.py` 中，还没有参数化。
- Gazebo 抓取对象名称、link 名称和 attach joint 名称目前写在 `grasp_attach_client.py` 中。
- `TaskManager` 采用顺序阻塞式流程，适合当前固定任务验证；后续可扩展为状态机或 behavior tree。
- `RobotCommander.stop()` 暂未实现主动取消正在执行的轨迹。

## 上游项目文档

本项目基于 AgileX Robotics Piper ROS 开源项目开发。原始 README 已保留：

- [中文上游 README](docs/upstream_README_CN.md)
- [英文上游 README](docs/upstream_README_EN.md)

