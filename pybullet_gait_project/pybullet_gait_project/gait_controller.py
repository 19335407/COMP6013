"""
Humanoid Gait Controller for Reduced-Gravity Environments
PyBullet-based simulation for testing walking stability across gravity levels

Author: Student Project - COMP6013
Date: 2025
"""

import pybullet as p
import pybullet_data
import numpy as np
import time
import os
import csv
from datetime import datetime


class GaitController:
    """
    Parameterised gait controller for humanoid walking simulation.
    Implements PD control with configurable gait parameters.
    """

    def __init__(self, gravity_level=1.0, gui=True):
        """
        Initialize the gait controller.

        Args:
            gravity_level: Gravity multiplier (1.0 = Earth, 0.38 = Mars, 0.16 = Moon)
            gui: Whether to show GUI visualization
        """
        self.gravity_level = gravity_level
        self.gui = gui

        # Gait parameters
        self.step_length = 0.4  # meters
        self.step_height = 0.08  # meters
        self.cadence = 1.2  # steps per second
        self.stance_ratio = 0.6  # fraction of gait cycle in stance

        # PD control gains
        self.kp = 100.0  # Proportional gain
        self.kd = 10.0   # Derivative gain

        # Adaptation parameters
        self.timing_scale = 1.0
        self.gain_scale = 1.0

        # Simulation state
        self.physics_client = None
        self.robot_id = None
        self.plane_id = None
        self.time_step = 1.0 / 240.0
        self.sim_time = 0.0

        # Joint indices (will be set after loading robot)
        self.joint_indices = {}

        # Logging
        self.log_data = []

    def setup_simulation(self):
        """Initialize PyBullet simulation environment."""
        if self.gui:
            self.physics_client = p.connect(p.GUI)
        else:
            self.physics_client = p.connect(p.DIRECT)

        p.setAdditionalSearchPath(pybullet_data.getDataPath())

        # Set gravity based on gravity_level
        gravity_z = -9.81 * self.gravity_level
        p.setGravity(0, 0, gravity_z)

        # Set time step
        p.setTimeStep(self.time_step)

        # Load ground plane
        self.plane_id = p.loadURDF("plane.urdf")

        # Load humanoid robot
        robot_urdf = os.path.join(os.path.dirname(__file__), "models", "simple_humanoid.urdf")
        if os.path.exists(robot_urdf):
            start_pos = [0, 0, 1.0]
            start_orientation = p.getQuaternionFromEuler([0, 0, 0])
            self.robot_id = p.loadURDF(robot_urdf, start_pos, start_orientation)
        else:
            print(f"Warning: URDF file not found at {robot_urdf}")
            print("Using default humanoid model...")
            # Use built-in humanoid if custom URDF not available
            self.robot_id = p.loadURDF("humanoid/humanoid.urdf", [0, 0, 1.0])

        # Get joint information
        self._setup_joints()

        # Set friction parameters
        p.changeDynamics(self.plane_id, -1, lateralFriction=1.0, spinningFriction=0.3)

        print(f"Simulation initialized with gravity level: {self.gravity_level}g")

    def _setup_joints(self):
        """Setup joint indices and names."""
        num_joints = p.getNumJoints(self.robot_id)
        for i in range(num_joints):
            joint_info = p.getJointInfo(self.robot_id, i)
            joint_name = joint_info[1].decode('utf-8')
            self.joint_indices[joint_name] = i

    def adapt_parameters(self):
        """
        Adapt gait parameters based on gravity level.
        Implements the adaptation strategies discussed in the thesis.
        """
        # Timing adjustment: slower cadence at lower gravity
        if self.gravity_level < 1.0:
            self.timing_scale = np.sqrt(self.gravity_level)
            self.cadence *= self.timing_scale

        # Gain scaling: reduce gains at lower gravity
        self.gain_scale = np.sqrt(self.gravity_level)
        self.kp *= self.gain_scale
        self.kd *= np.power(self.gravity_level, 0.7)

        # Step length reduction
        if self.gravity_level < 0.5:
            self.step_length *= (0.5 + 0.5 * self.gravity_level)

        # Increase stance ratio for stability
        if self.gravity_level < 0.3:
            self.stance_ratio = min(0.75, self.stance_ratio + 0.1)

        print(f"Adapted parameters for {self.gravity_level}g:")
        print(f"  Cadence: {self.cadence:.2f} steps/s")
        print(f"  Step length: {self.step_length:.3f} m")
        print(f"  Kp: {self.kp:.1f}, Kd: {self.kd:.1f}")

    def generate_gait_trajectory(self, phase):
        """
        Generate target joint angles for given gait phase.

        Args:
            phase: Current phase in gait cycle [0, 1]

        Returns:
            Dictionary of target joint angles
        """
        targets = {}

        # Hip joint trajectories
        hip_swing_amplitude = 0.3 * (self.step_length / 0.4)

        # Left leg
        left_phase = phase
        if left_phase < self.stance_ratio:
            # Stance phase
            targets['left_hip'] = -hip_swing_amplitude + 2 * hip_swing_amplitude * (left_phase / self.stance_ratio)
            targets['left_knee'] = 0.1
        else:
            # Swing phase
            swing_progress = (left_phase - self.stance_ratio) / (1 - self.stance_ratio)
            targets['left_hip'] = hip_swing_amplitude - 2 * hip_swing_amplitude * swing_progress
            targets['left_knee'] = 0.5 * np.sin(np.pi * swing_progress)

        # Right leg (180 degrees out of phase)
        right_phase = (phase + 0.5) % 1.0
        if right_phase < self.stance_ratio:
            targets['right_hip'] = -hip_swing_amplitude + 2 * hip_swing_amplitude * (right_phase / self.stance_ratio)
            targets['right_knee'] = 0.1
        else:
            swing_progress = (right_phase - self.stance_ratio) / (1 - self.stance_ratio)
            targets['right_hip'] = hip_swing_amplitude - 2 * hip_swing_amplitude * swing_progress
            targets['right_knee'] = 0.5 * np.sin(np.pi * swing_progress)

        return targets

    def apply_pd_control(self, targets):
        """
        Apply PD control to track target joint angles.

        Args:
            targets: Dictionary of target joint angles
        """
        for joint_name, target_angle in targets.items():
            if joint_name in self.joint_indices:
                joint_idx = self.joint_indices[joint_name]

                # Get current joint state
                joint_state = p.getJointState(self.robot_id, joint_idx)
                current_pos = joint_state[0]
                current_vel = joint_state[1]

                # PD control torque
                position_error = target_angle - current_pos
                velocity_error = 0 - current_vel  # Target velocity is 0

                torque = self.kp * position_error + self.kd * velocity_error

                # Apply torque
                p.setJointMotorControl2(
                    self.robot_id,
                    joint_idx,
                    p.TORQUE_CONTROL,
                    force=torque
                )

    def check_stability(self):
        """
        Check robot stability and detect falls.

        Returns:
            dict: Stability metrics
        """
        # Get base position and orientation
        pos, orn = p.getBasePositionAndOrientation(self.robot_id)
        euler = p.getEulerFromQuaternion(orn)

        # Center of mass height
        com_height = pos[2]

        # Torso pitch and roll angles
        pitch = euler[1]
        roll = euler[0]

        # Check for fall
        fallen = False
        fall_reason = None

        if com_height < 0.5:
            fallen = True
            fall_reason = "CoM too low"
        elif abs(pitch) > np.radians(30):
            fallen = True
            fall_reason = "Pitch divergence"
        elif abs(roll) > np.radians(30):
            fallen = True
            fall_reason = "Lateral instability"

        return {
            'com_height': com_height,
            'pitch': np.degrees(pitch),
            'roll': np.degrees(roll),
            'fallen': fallen,
            'fall_reason': fall_reason
        }

    def get_foot_contacts(self):
        """
        Get foot contact information.

        Returns:
            dict: Contact information for each foot
        """
        contacts = {'left': False, 'right': False, 'left_slip': 0, 'right_slip': 0}

        contact_points = p.getContactPoints(self.robot_id, self.plane_id)

        for contact in contact_points:
            link_index = contact[3]
            contact_force = contact[9]

            # Determine which foot based on link index
            # (This depends on URDF structure)
            if link_index in [3, 4]:  # Left foot links
                contacts['left'] = True
                contacts['left_slip'] = abs(contact[11])  # Lateral friction
            elif link_index in [7, 8]:  # Right foot links
                contacts['right'] = True
                contacts['right_slip'] = abs(contact[11])

        return contacts

    def log_state(self, step_count, phase):
        """Log current simulation state."""
        stability = self.check_stability()
        contacts = self.get_foot_contacts()

        self.log_data.append({
            'time': self.sim_time,
            'step_count': step_count,
            'phase': phase,
            'com_height': stability['com_height'],
            'pitch': stability['pitch'],
            'roll': stability['roll'],
            'left_contact': contacts['left'],
            'right_contact': contacts['right'],
            'left_slip': contacts['left_slip'],
            'right_slip': contacts['right_slip'],
            'fallen': stability['fallen']
        })

    def save_logs(self, filename=None):
        """Save logged data to CSV file."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/gait_log_{self.gravity_level}g_{timestamp}.csv"

        os.makedirs(os.path.dirname(filename), exist_ok=True)

        if self.log_data:
            keys = self.log_data[0].keys()
            with open(filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(self.log_data)
            print(f"Logs saved to {filename}")

    def run_simulation(self, duration=10.0, adapt=True):
        """
        Run the gait simulation.

        Args:
            duration: Simulation duration in seconds
            adapt: Whether to apply gravity adaptation

        Returns:
            dict: Simulation results
        """
        self.setup_simulation()

        if adapt:
            self.adapt_parameters()

        step_count = 0
        start_time = time.time()

        print(f"\nRunning simulation for {duration} seconds...")
        print(f"Gravity: {self.gravity_level}g, Adaptation: {'ON' if adapt else 'OFF'}")

        while self.sim_time < duration:
            # Calculate gait phase
            cycle_time = 1.0 / self.cadence
            phase = (self.sim_time % cycle_time) / cycle_time

            # Generate and apply control
            targets = self.generate_gait_trajectory(phase)
            self.apply_pd_control(targets)

            # Step simulation
            p.stepSimulation()
            self.sim_time += self.time_step

            # Check for step completion
            if phase < self.time_step / cycle_time:
                step_count += 1

            # Log state periodically
            if int(self.sim_time * 100) % 10 == 0:
                self.log_state(step_count, phase)

            # Check stability
            stability = self.check_stability()
            if stability['fallen']:
                print(f"\nFall detected at t={self.sim_time:.2f}s: {stability['fall_reason']}")
                break

            # Slow down for visualization if GUI
            if self.gui:
                elapsed = time.time() - start_time
                expected = self.sim_time
                if elapsed < expected:
                    time.sleep(expected - elapsed)

        # Final results
        results = {
            'gravity_level': self.gravity_level,
            'duration': self.sim_time,
            'steps_completed': step_count,
            'adapted': adapt,
            'final_stability': self.check_stability()
        }

        print(f"\nSimulation complete:")
        print(f"  Time: {self.sim_time:.2f} seconds")
        print(f"  Steps completed: {step_count}")

        self.save_logs()

        return results

    def cleanup(self):
        """Disconnect from PyBullet."""
        if self.physics_client is not None:
            p.disconnect()


def run_gravity_comparison(gravity_levels=[1.0, 0.38, 0.16, 0.05], duration=10.0):
    """
    Run simulation across multiple gravity levels for comparison.

    Args:
        gravity_levels: List of gravity multipliers to test
        duration: Simulation duration for each test
    """
    results = []

    for g in gravity_levels:
        print(f"\n{'='*50}")
        print(f"Testing gravity level: {g}g")
        print('='*50)

        # Test without adaptation
        controller = GaitController(gravity_level=g, gui=False)
        result_baseline = controller.run_simulation(duration=duration, adapt=False)
        result_baseline['condition'] = 'baseline'
        results.append(result_baseline)
        controller.cleanup()

        # Test with adaptation
        controller = GaitController(gravity_level=g, gui=False)
        result_adapted = controller.run_simulation(duration=duration, adapt=True)
        result_adapted['condition'] = 'adapted'
        results.append(result_adapted)
        controller.cleanup()

    # Print summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print('='*60)
    print(f"{'Gravity':<10} {'Condition':<12} {'Duration (s)':<15} {'Steps':<10}")
    print('-'*60)

    for r in results:
        print(f"{r['gravity_level']:<10} {r['condition']:<12} {r['duration']:<15.2f} {r['steps_completed']:<10}")

    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='PyBullet Humanoid Gait Simulation')
    parser.add_argument('--gravity', type=float, default=1.0,
                        help='Gravity level (1.0=Earth, 0.38=Mars, 0.16=Moon)')
    parser.add_argument('--duration', type=float, default=10.0,
                        help='Simulation duration in seconds')
    parser.add_argument('--no-adapt', action='store_true',
                        help='Disable gravity adaptation')
    parser.add_argument('--no-gui', action='store_true',
                        help='Run without GUI')
    parser.add_argument('--compare', action='store_true',
                        help='Run comparison across multiple gravity levels')

    args = parser.parse_args()

    if args.compare:
        run_gravity_comparison()
    else:
        controller = GaitController(gravity_level=args.gravity, gui=not args.no_gui)
        controller.run_simulation(duration=args.duration, adapt=not args.no_adapt)
        controller.cleanup()
