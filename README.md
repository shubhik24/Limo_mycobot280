#///////////////////////////////////////////////////////////////////////////////// limo_cobot_sim////////////////////////////////////////////////////////////////////////////////////////////////
# Environment Setup Requirements

To successfully run this Limo + MyCobot workspace on a new system, you need to install the following OS, ROS 2 distribution, and specific system dependencies.

## 1. Operating System & Base ROS 2
*   **OS**: Ubuntu 22.04 LTS (Jammy Jellyfish)
*   **ROS 2**: Humble Hawksbill

Install the `ros-humble-desktop` full version to get core tools like RViz2 and rqt:
```bash
sudo apt update
sudo apt install ros-humble-desktop
```

## 2. Gazebo Simulator (Ignition Fortress)
ROS 2 Humble uses **Ignition Fortress** (also known as Gazebo 6) as its default modern Gazebo simulator.

```bash
sudo apt install ignition-fortress
```

## 3. ROS 2 <-> Gazebo Bridge
These packages allow ROS 2 topics (`/cmd_vel`, `/joint_states`, etc.) to communicate seamlessly with Gazebo.

```bash
sudo apt install ros-humble-ros-gz \
                 ros-humble-ros-gz-sim \
                 ros-humble-ros-gz-bridge \
                 ros-humble-ros-gz-interfaces
```

## 4. Hardware Control (`ros2_control`)
These packages provide the controller manager, the standard controllers (like the trajectory controller for the arm), and the specific hardware interface that links `ros2_control` directly into Gazebo.

```bash
sudo apt install ros-humble-ros2-control \
                 ros-humble-ros2-controllers \
                 ros-humble-ign-ros2-control
```
> [!IMPORTANT]
> The `ros-humble-ign-ros2-control` package is crucial! Without it, Gazebo will not be able to load your hardware interface or spawn controllers.

## 5. Build Tools & Utilities
You need Xacro to parse your robot descriptions and Colcon to build the workspace.

```bash
sudo apt install python3-colcon-common-extensions \
                 ros-humble-xacro \
                 ros-humble-joint-state-publisher \
                 ros-humble-joint-state-publisher-gui
```

## Installation One-Liner
For convenience, here is a single command to install all the necessary ROS 2 dependencies on a fresh Humble system:

```bash
sudo apt update && sudo apt install -y \
  ignition-fortress \
  ros-humble-ros-gz \
  ros-humble-ros-gz-sim \
  ros-humble-ros-gz-bridge \
  ros-humble-ros-gz-interfaces \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-ign-ros2-control \
  ros-humble-xacro \
  python3-colcon-common-extensions
```

## Compiling the Workspace
Once you clone your workspace repository to the new machine, ensure you run `rosdep` to catch anything that might have been missed before building:

```bash
cd ~/your_workspace
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
```


### 1. Kill All Old ROS 2 and Gazebo Processes
To clean up your environment and control the robot, you can use the commands below.
If you have lingering processes causing "already loaded" or "address already in use" errors, use this one-liner to forcefully terminate them:

```bash
killall -9 ign ruby _ros2_daemon controller_manager robot_state_publisher parameter_bridge ros2 || true
```

### 2. Launch the Limobase Mycobot280arm and adaptive gripper

Main Launch file: `limo_cobot_sim.launch.py`
```bash
source install/setup.bash
ros2 launch limo_gazebo_sim limo_cobot_sim.launch.py
```

### 2. Move the Limo Base
The Limo's wheels are controlled via the `/cmd_vel` topic, which is bridged to Gazebo. You can publish a `geometry_msgs/msg/Twist` message to drive it around.

**Move forward and turn slightly:**
```bash
ros2 topic pub -1 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.2}}"
```

**Stop the base:**
```bash
ros2 topic pub -1 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
```

### 3. Move the MyCobot Arm
The arm is controlled by the `mycobot_arm_controller` (a `JointTrajectoryController`). You can publish a trajectory containing the desired joint positions (in radians) and the time it should take to reach them.

**Move the arm to a new position:**
```bash

ros2 topic pub -1 /mycobot_arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory "{
  joint_names: [
    'joint2_to_joint1', 
    'joint3_to_joint2', 
    'joint4_to_joint3', 
    'joint5_to_joint4', 
    'joint6_to_joint5', 
    'joint6output_to_joint6'
  ],
  points: [
    {
      positions: [0.5, -0.5, 0.5, -0.5, 0.5, 0.0],
      time_from_start: {sec: 2, nanosec: 0}
    }
  ]
}"

```

**Reset the arm to the home/upright position:**
```bash
ros2 topic pub -1 /mycobot_arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory "{joint_names: ['joint2_to_joint1', 'joint3_to_joint2', 'joint4_to_joint3', 'joint5_to_joint4', 'joint6_to_joint5', 'joint6output_to_joint6'], points: [{positions: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], time_from_start: {sec: 2, nanosec: 0}}]}"
```

### 4. Move the Gripper
The gripper is controlled by the `mycobot_gripper_controller` (a `JointGroupPositionController`). It takes a simple array of numbers.

**Open the gripper:**
```bash
ros2 topic pub -1 /mycobot_gripper_controller/commands std_msgs/msg/Float64MultiArray "{data: [-0.7]}"
```
**Close the gripper:**
```bash
ros2 topic pub -1 /mycobot_gripper_controller/commands std_msgs/msg/Float64MultiArray "{data: [0.15]}"
```
*(You can change data to values between `-0.7` and `0.15` as defined by the joint limits in your URDF).*

Let me know if you run into any issues testing these!
