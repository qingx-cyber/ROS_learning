from gazebo_model_attachment_plugin_msgs.srv import Attach, Detach
import rclpy


class GraspAttachClient:
    def __init__(self, node: rclpy.node.Node):
        self.node = node
        self.attach_client = node.create_client(
            Attach,
            '/gazebo/attach',
        )
        self.detach_client = node.create_client(
            Detach,
            '/gazebo/detach',
        )

        self.joint_name = 'piper_cube_grasp_joint'
        self.parent_model = 'piper'
        self.parent_link = 'grasp_attach_link'
        self.child_model = 'cute_cube'
        self.child_link = 'cube_link'
        self.attached = False

        node.get_logger().info('GraspAttachClient: waiting for attach service...')
        self.attach_client.wait_for_service()
        node.get_logger().info('GraspAttachClient: waiting for detach service...')
        self.detach_client.wait_for_service()
        node.get_logger().info('GraspAttachClient: services connected.')

    def attach_cube(self):
        if self.attached:
            self.node.get_logger().info('GraspAttachClient: cube already attached.')
            return True

        request = Attach.Request()
        request.joint_name = self.joint_name
        request.model_name_1 = self.parent_model
        request.link_name_1 = self.parent_link
        request.model_name_2 = self.child_model
        request.link_name_2 = self.child_link

        self.node.get_logger().info(
            f'Attaching {self.child_model}::{self.child_link} '
            f'to {self.parent_model}::{self.parent_link}'
        )
        future = self.attach_client.call_async(request)
        rclpy.spin_until_future_complete(self.node, future)

        response = future.result()
        if response is None:
            self.node.get_logger().error('Attach failed: no response received')
            return False

        if not response.success:
            self.node.get_logger().error(f'Attach failed: {response.message}')
            return False

        self.attached = True
        self.node.get_logger().info('Attach complete.')
        return True

    def detach_cube(self):
        if not self.attached:
            self.node.get_logger().info('GraspAttachClient: cube is not attached.')
            return True

        request = Detach.Request()
        request.joint_name = self.joint_name
        request.model_name_1 = self.parent_model
        request.model_name_2 = self.child_model

        self.node.get_logger().info(
            f'Detaching {self.child_model} from {self.parent_model}'
        )
        future = self.detach_client.call_async(request)
        rclpy.spin_until_future_complete(self.node, future)

        response = future.result()
        if response is None:
            self.node.get_logger().error('Detach failed: no response received')
            return False

        if not response.success:
            self.node.get_logger().error(f'Detach failed: {response.message}')
            return False

        self.attached = False
        self.node.get_logger().info('Detach complete.')
        return True
