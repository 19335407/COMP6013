import pybullet as p
import pybullet_data
import time
import math


def main():
    # --- 1. 初始化环境 ---
    p.connect(p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())

    # 设置标准重力
    p.setGravity(0, 0, -9.81)
    p.loadURDF("plane.urdf")

    # 假设使用 stable_humanoid.urdf
    # 起始位置需要让脚掌低于 1.15m (因为躯干中心在 1.15m 处)
    startPos = [0, 0, 1.0]  # 调整起始高度，确保脚掌在地面上
    startOrn = p.getQuaternionFromEuler([0, 0, 0])

    try:
        robotId = p.loadURDF("simple_humanoid.urdf", startPos, startOrn, useFixedBase=False)
    except Exception as e:
        print(f"!!! 错误: 无法加载 URDF 文件。请确保 'stable_humanoid.urdf' 存在。错误信息: {e}")
        return

    # --- 2. 关节索引映射 ---
    joints = {}
    for i in range(p.getNumJoints(robotId)):
        info = p.getJointInfo(robotId, i)
        name = info[1].decode('utf-8')
        joints[name] = i

    # --- 3. 调试滑块设置 (仅保留刚度调节) ---

    # 需要较高的 Kp 和 Kd 来抵抗重力
    Kp_GainID = p.addUserDebugParameter("01. Kp (刚度)", 50, 500, 200)  # 增大 Kp 范围
    Kd_GainID = p.addUserDebugParameter("02. Kd (阻尼)", 5, 50, 20)

    # 目标姿态：所有关节目标角度都设为 0（直立姿态）
    target_joint_angle = 0.0

    print("--- 启动固定站立模式：机器人将僵硬地站立 ---")

    dt = 1. / 240.

    # --- 4. 站立控制循环 ---
    while p.isConnected():

        # 读取 PD 参数
        kp_base = p.readUserDebugParameter(Kp_GainID)
        kd_base = p.readUserDebugParameter(Kd_GainID)
        max_force = kp_base * 2

        # 遍历所有关键关节，强制它们保持在 target_joint_angle (0.0)
        control_joints = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
        ]

        for name in control_joints:
            # 使用高增益 PD 控制器，将关节位置强制锁定在 0 度
            p.setJointMotorControl2(robotId, joints[name], p.POSITION_CONTROL,
                                    targetPosition=target_joint_angle,
                                    force=max_force,
                                    positionGain=kp_base,
                                    velocityGain=kd_base)

        # 摄像机跟随 (保持静止)
        pos, _ = p.getBasePositionAndOrientation(robotId)
        p.resetDebugVisualizerCamera(cameraDistance=2.0, cameraYaw=50, cameraPitch=-20, cameraTargetPosition=pos)

        p.stepSimulation()
        time.sleep(dt)


if __name__ == '__main__':
    main()