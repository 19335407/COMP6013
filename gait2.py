import pybullet as p
import pybullet_data
import time
from math import pi, sin


def get_robot_pitch(robotId):

    # 获取基座的位置和姿态(四元数)
    pos, orn = p.getBasePositionAndOrientation(robotId)
    # 将四元数转换为欧拉角 [roll, pitch, yaw]
    euler = p.getEulerFromQuaternion(orn)
    # 返回 pitch (索引为1)
    return euler[1]


def main():
    # --- 1. 初始化 ---
    p.connect(p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)

    # 加载地面
    p.loadURDF("plane.urdf")

    # 加载机器人
    startPos: list[int | float] = [0, 0, 1.0]  # 稍微抬高一点
    startOrn = p.getQuaternionFromEuler([0, 0, 0])

    try:
        robotId = p.loadURDF("simple_humanoid.urdf", startPos, startOrn, useFixedBase=False)
    except:
        print("错误：找不到 simple_humanoid.urdf")
        return

    # --- 2. 关节映射 ---
    joint_indices = {}
    for i in range(p.getNumJoints(robotId)):
        info = p.getJointInfo(robotId, i)
        joint_name = info[1].decode('utf-8')
        joint_indices[joint_name] = i

    # --- 3. UI 调试参数 ---

    # 3.1 基础参数
    speedId = p.addUserDebugParameter("Walk Speed", 0, 15, 6)

    # 3.2 平衡参数 (核心部分)
    # Balance Gain (Kp): 决定了机器人对倾斜的反应有多剧烈
    # 建议范围 0 (无反馈) 到 2.0 (强反馈)
    balanceId = p.addUserDebugParameter("Balance Gain (Kp)", 0, 2.0, 0.8)

    # Target Pitch: 允许你手动设定机器人的“默认倾斜角”，比如让它稍微前倾一点走路
    targetPitchId = p.addUserDebugParameter("Target Pitch Bias", -0.5, 0.5, 0.0)

    print("--- 模拟开始 ---")
    print("提示：试着拖动 Balance Gain 滑块。设为0时机器人容易摔倒，设为0.8时会自我修正。")

    t = 0
    while p.isConnected():
        # --- A. 获取传感器数据 (IMU) ---
        current_pitch = get_robot_pitch(robotId)

        # --- B. 读取 UI 参数 ---
        walk_speed = p.readUserDebugParameter(speedId)
        k_p = p.readUserDebugParameter(balanceId)  # 比例增益
        pitch_bias = p.readUserDebugParameter(targetPitchId)  # 目标角度偏差

        # --- C. 计算平衡反馈 (闭环控制核心) ---
        # 我们的目标是让 pitch 接近 pitch_bias (通常是0，即直立)
        # 误差 = (当前倾斜 - 目标倾斜)
        error = current_pitch - pitch_bias

        # 反馈量 = 误差 * 增益
        # 这里的符号 (+/-) 取决于 URDF 的关节轴定义。
        # 如果机器人向前倒 (pitch变化)，我们需要髋关节往反方向转来抵消。
        feedback_correction = error * k_p

        # --- D. 态生成 (正弦波) ---
        phase_l = t * walk_speed
        phase_r = t * walk_speed + pi

        # 基础态角度
        base_hip_l = sin(phase_l) * 0.5
        base_hip_r = sin(phase_r) * 0.5

        # --- E. 融合控制 (态 + 平衡反馈) ---
        # 我们将平衡修正量叠加到髋关节(Hip)的目标位置上
        # 注意：这里假设髋关节控制大腿的前后摆动
        # 如果机器人向前倾 (pitch > 0), feedback_correction > 0
        # 我们希望髋关节把上半身拉回来 (或者腿踢出去)，这通常意味着增加或减少关节角
        # 如果发现越走越歪，请把这里的 + 改为 -
        target_hip_l = base_hip_l - feedback_correction
        target_hip_r = base_hip_r - feedback_correction

        # 膝盖和脚踝保持简单的开环控制，也可以加入反馈，但这里先保持简单
        target_knee_l = max(0, sin(phase_l)) * 0.8
        target_knee_r = max(0, sin(phase_r)) * 0.8

        target_ankle_l = -sin(phase_l) * 0.3
        target_ankle_r = -sin(phase_r) * 0.3

        # --- F. 执行控制 ---
        # 左腿
        p.setJointMotorControl2(robotId, joint_indices['left_hip_joint'], p.POSITION_CONTROL, target_hip_l, force=120)
        p.setJointMotorControl2(robotId, joint_indices['left_knee_joint'], p.POSITION_CONTROL, target_knee_l, force=120)
        p.setJointMotorControl2(robotId, joint_indices['left_ankle_joint'], p.POSITION_CONTROL, target_ankle_l,
                                force=120)

        # 右腿
        p.setJointMotorControl2(robotId, joint_indices['right_hip_joint'], p.POSITION_CONTROL, target_hip_r, force=120)
        p.setJointMotorControl2(robotId, joint_indices['right_knee_joint'], p.POSITION_CONTROL, target_knee_r,
                                force=120)
        p.setJointMotorControl2(robotId, joint_indices['right_ankle_joint'], p.POSITION_CONTROL, target_ankle_r,
                                force=120)

        # 摄像机跟随
        pos, _ = p.getBasePositionAndOrientation(robotId)
        p.resetDebugVisualizerCamera(cameraDistance=2.0, cameraYaw=50, cameraPitch=-20, cameraTargetPosition=pos)

        p.stepSimulation()
        time.sleep(1. / 240.)
        t += 1. / 240.


if __name__ == '__main__':
    main()