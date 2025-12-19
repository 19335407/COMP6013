import pybullet as p
import pybullet_data
import time
import math


def main():
    # --- 1. 初始化 ---
    p.connect(p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)

    # 加载地面
    planeId = p.loadURDF("plane.urdf")

    # 加载我们刚刚设计的机器人
    # 起始位置设高一点，防止一开始就卡在地理
    startPos = [0, 0, 1.5]
    startOrn = p.getQuaternionFromEuler([0, 0, 0])

    try:
        robotId = p.loadURDF("simple_humanoid.urdf", startPos, startOrn, useFixedBase=False)
    except:
        print("错误：找不到 simple_humanoid.urdf，请确保文件在同一目录下。")
        return

    # --- 2. 获取关节索引字典 ---
    # 这步很重要，自动根据名字找到 ID，防止手动输入 ID 出错
    joint_indices = {}
    for i in range(p.getNumJoints(robotId)):
        info = p.getJointInfo(robotId, i)
        joint_name = info[1].decode('utf-8')
        joint_indices[joint_name] = i
        print(f"Found Joint: {joint_name} -> ID: {i}")

    # 定义我们要控制的关节列表 (与 URDF 中的名字一致)
    legs = {
        'left': ['left_hip_joint', 'left_knee_joint', 'left_ankle_joint'],
        'right': ['right_hip_joint', 'right_knee_joint', 'right_ankle_joint']
    }

    # --- 3. 添加用户调试参数 (UI 滑块) ---
    # 添加一个控制重力的滑块，范围 -20 到 0，初始值 -9.81
    gravId = p.addUserDebugParameter("Gravity Z", -20, 0, -9.81)

    # 添加一个控制步态速度的滑块
    speedId = p.addUserDebugParameter("Walk Speed", 0, 20, 8)

    # --- 4. 模拟循环 ---
    t = 0
    while p.isConnected():
        # 4.1 实时更新重力
        new_grav = p.readUserDebugParameter(gravId)
        p.setGravity(0, 0, new_grav)

        # 4.2 简单的步态生成器 (正弦波控制)
        walk_speed = p.readUserDebugParameter(speedId)

        # 计算相位 (Phase)
        # 左腿和右腿相位相差 PI (180度)
        phase_l = t * walk_speed
        phase_r = t * walk_speed + math.pi

        # 简单的逆运动学模拟 (拟合关节角度)
        # Hip (髋关节): 负责前后摆动
        hip_amp = 0.5
        target_hip_l = math.sin(phase_l) * hip_amp
        target_hip_r = math.sin(phase_r) * hip_amp

        # Knee (膝关节): 负责抬腿 (只在摆动时弯曲，支撑时伸直)
        # 我们使用 max(0, sin) 来模拟只向后弯曲
        knee_amp = 0.8
        target_knee_l = max(0, math.sin(phase_l)) * knee_amp
        target_knee_r = max(0, math.sin(phase_r)) * knee_amp

        # Ankle (踝关节): 保持脚掌水平，通常与髋关节反向抵消一点
        ankle_amp = 0.3
        target_ankle_l = -math.sin(phase_l) * ankle_amp
        target_ankle_r = -math.sin(phase_r) * ankle_amp

        # 4.3 应用控制
        # 左腿
        p.setJointMotorControl2(robotId, joint_indices['left_hip_joint'], p.POSITION_CONTROL, target_hip_l, force=100)
        p.setJointMotorControl2(robotId, joint_indices['left_knee_joint'], p.POSITION_CONTROL, target_knee_l, force=100)
        p.setJointMotorControl2(robotId, joint_indices['left_ankle_joint'], p.POSITION_CONTROL, target_ankle_l,
                                force=100)

        # 右腿
        p.setJointMotorControl2(robotId, joint_indices['right_hip_joint'], p.POSITION_CONTROL, target_hip_r, force=100)
        p.setJointMotorControl2(robotId, joint_indices['right_knee_joint'], p.POSITION_CONTROL, target_knee_r,
                                force=100)
        p.setJointMotorControl2(robotId, joint_indices['right_ankle_joint'], p.POSITION_CONTROL, target_ankle_r,
                                force=100)

        # 4.4 摄像机跟踪机器人
        # 获取躯干位置
        pos, _ = p.getBasePositionAndOrientation(robotId)
        p.resetDebugVisualizerCamera(cameraDistance=2.5, cameraYaw=50, cameraPitch=-35, cameraTargetPosition=pos)

        p.stepSimulation()
        time.sleep(1. / 240.)
        t += 1. / 240.


if __name__ == '__main__':
    main()