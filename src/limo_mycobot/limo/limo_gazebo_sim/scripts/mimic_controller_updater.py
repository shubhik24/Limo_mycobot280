#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

class MimicControllerUpdater(Node):
    def __init__(self):
        super().__init__('mimic_controller_updater')
        self.subscription = self.create_subscription(
            JointState,
            '/joint_states',
            self.listener_callback,
            10)
        self.publisher = self.create_publisher(Float64MultiArray, '/mimic_controller/commands', 10)
        
        # Mapping array: multipliers for each joint in the mimic_controller
        # Order must match mycobot_controllers.yaml:
        # [left2 (1.0), left1 (-1.0), right3 (-1.0), right2 (-1.0), right1 (1.0)]
        self.multipliers = [1.0, -1.0, -1.0, -1.0, 1.0]

    def listener_callback(self, msg):
        try:
            # Find the position of the main gripper_controller joint
            idx = msg.name.index('gripper_controller')
            gripper_pos = msg.position[idx]
            
            # Create command array for the mimic controller
            cmd_msg = Float64MultiArray()
            cmd_msg.data = [gripper_pos * m for m in self.multipliers]
            
            # Publish to mimic_controller
            self.publisher.publish(cmd_msg)
        except ValueError:
            # 'gripper_controller' not in joint_states yet, ignore
            pass

def main(args=None):
    rclpy.init(args=args)
    node = MimicControllerUpdater()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
