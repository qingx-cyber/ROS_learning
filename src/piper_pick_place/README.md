# piper_pick_place

`piper_pick_place` 是本仓库中的自研 ROS 2 Python 包，用于在 Piper 机械臂仿真环境中执行固定流程的抓取放置任务。

该包不包含 Piper 底层驱动、机器人模型或 MoveIt 配置；这些能力来自仓库中的上游 Piper ROS 相关包。本包主要负责把 MoveIt 位姿规划、夹爪 action 控制和 Gazebo attach/detach 服务组织成一个完整任务。

## 模块说明

| 模块 | 说明 |
|---|---|
| `main_task.py` | 主入口。初始化 ROS 2，创建 `RobotCommander`、`TaskManager`、`GripperExecutor` 和 `GraspAttachClient`，然后执行完整任务 |
| `task_manager.py` | 任务编排层。描述 pick-and-place 的步骤顺序，不直接处理 MoveIt、action 或 service 细节 |
| `robot_commander.py` | 机器人任务接口。封装当前位姿读取和目标位姿运动 |
| `move_to_pose.py` | MoveIt 客户端。负责设置 pose target、规划轨迹和执行轨迹 |
| `gripper_executor.py` | 夹爪执行器。通过 `/gripper_controller/follow_joint_trajectory` 控制 `joint7` |
| `arm_executor.py` | 关节轨迹执行器。通过 `/arm_controller/follow_joint_trajectory` 控制 `joint1` 到 `joint6` |
| `grasp_attach_client.py` | Gazebo 抓取约束客户端。调用 `/gazebo/attach` 和 `/gazebo/detach` |
| `poses.py` | 固定任务位姿配置 |

## 节点入口

`setup.py` 中注册了以下 console scripts：

| 命令 | 用途 |
|---|---|
| `main_task` | 执行完整抓取放置流程 |
| `task_manager` | 任务管理器相关入口 |
| `arm_executor` | 机械臂关节轨迹控制测试入口 |
| `move_to_pose` | MoveIt 位姿运动测试入口 |
| `test_pose` | 目标位姿测试 |
| `test_gripper` | 夹爪动作测试 |
| `test_grasp_friction` | Gazebo 抓取/摩擦相关测试 |
| `test_step1` | 分步骤调试入口 |

## 依赖

ROS 2 包依赖在 `package.xml` 中声明，主要包括：

- `rclpy`
- `geometry_msgs`
- `trajectory_msgs`
- `control_msgs`
- `action_msgs`
- `moveit_msgs`
- `tf2_ros`
- `gazebo_model_attachment_plugin_msgs`

运行前需要保证以下组件已经启动并可用：

- Piper 机器人仿真或真实控制环境
- MoveIt 相关 action/service
- `/arm_controller/follow_joint_trajectory`
- `/gripper_controller/follow_joint_trajectory`
- `/gazebo/attach`
- `/gazebo/detach`

## 构建

在工作空间根目录执行：

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select piper_pick_place
source install/setup.bash
```

如果依赖包还没有构建过，先在工作空间根目录执行：

```bash
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

## 运行完整任务

先启动 Piper 仿真、控制器、MoveIt 和 Gazebo attach/detach 服务，然后运行：

```bash
ros2 run piper_pick_place main_task
```

任务流程：

1. `HOME_POSE`
2. `PRE_GRASP_POSE`
3. 打开夹爪
4. `GRASP_POSE`
5. 闭合夹爪
6. attach `cute_cube`
7. 回到 `PRE_GRASP_POSE`
8. `PLACE_POSE`
9. detach `cute_cube`
10. 打开夹爪
11. 回到 `HOME_POSE`
12. 完全闭合夹爪

## 固定配置

当前任务中有几类配置仍然是硬编码的：

| 配置 | 文件 | 当前值 |
|---|---|---|
| 任务位姿 | `poses.py` | `HOME_POSE`、`PRE_GRASP_POSE`、`GRASP_POSE`、`PLACE_POSE` |
| 机械臂 action | `arm_executor.py` | `/arm_controller/follow_joint_trajectory` |
| 夹爪 action | `gripper_executor.py` | `/gripper_controller/follow_joint_trajectory` |
| attach service | `grasp_attach_client.py` | `/gazebo/attach` |
| detach service | `grasp_attach_client.py` | `/gazebo/detach` |
| 被抓物体 | `grasp_attach_client.py` | `cute_cube::cube_link` |
| 机械臂 attach link | `grasp_attach_client.py` | `piper::grasp_attach_link` |

## 调试建议

先分别验证 MoveIt 位姿运动、夹爪 action 和 Gazebo attach/detach 服务，再运行完整任务：

```bash
ros2 run piper_pick_place test_pose
ros2 run piper_pick_place test_gripper
ros2 run piper_pick_place test_grasp_friction
```

如果完整任务运行失败，优先检查：

- MoveIt 规划服务和执行 action 是否已启动。
- `/tf` 中是否能查到末端 link 相对于规划坐标系的变换。
- Gazebo 中模型名和 link 名是否与 `grasp_attach_client.py` 一致。
- 夹爪 controller 是否已经加载并处于 active 状态。
- `poses.py` 中的目标位姿是否在当前场景内可达。

## 后续可扩展方向

- 将位姿、模型名、link 名和 action/service 名称改为 ROS 参数。
- 为 `TaskManager` 增加每一步返回值检查和恢复策略。
- 将顺序阻塞式流程升级为状态机或 behavior tree。
- 增加 launch 文件，一次性启动仿真、MoveIt 和任务节点。
- 增加自动化测试或录制可复现的仿真场景。

