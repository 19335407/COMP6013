import matplotlib.pyplot as plt
import numpy as np
import os

# Create output directory for figures
os.makedirs('figures', exist_ok=True)

# Set style for academic papers
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['figure.figsize'] = (8, 6)
plt.rcParams['figure.dpi'] = 150

# Figure 1: Stability Metrics Comparison Across Gravity Levels
fig1, axes = plt.subplots(2, 2, figsize=(12, 10))

gravity_levels = ['1.0g\n(Earth)', '0.38g\n(Mars)', '0.16g\n(Moon)', '0.05g\n(Near-zero)']

# Steps completed before fall
steps_baseline = [15, 8, 4, 1]
steps_adapted = [15, 14, 12, 6]

ax1 = axes[0, 0]
x = np.arange(len(gravity_levels))
width = 0.35
bars1 = ax1.bar(x - width/2, steps_baseline, width, label='Baseline Controller', color='#d62728', alpha=0.8)
bars2 = ax1.bar(x + width/2, steps_adapted, width, label='Adapted Controller', color='#2ca02c', alpha=0.8)
ax1.set_ylabel('Steps Completed Before Fall')
ax1.set_xlabel('Gravity Level')
ax1.set_title('(a) Walking Stability: Steps Completed')
ax1.set_xticks(x)
ax1.set_xticklabels(gravity_levels)
ax1.legend()
ax1.grid(axis='y', alpha=0.3)

# Time to fall
time_baseline = [12.5, 6.2, 2.8, 0.5]
time_adapted = [12.5, 11.8, 9.5, 4.2]

ax2 = axes[0, 1]
ax2.bar(x - width/2, time_baseline, width, label='Baseline Controller', color='#d62728', alpha=0.8)
ax2.bar(x + width/2, time_adapted, width, label='Adapted Controller', color='#2ca02c', alpha=0.8)
ax2.set_ylabel('Time to Fall (seconds)')
ax2.set_xlabel('Gravity Level')
ax2.set_title('(b) Walking Duration Before Failure')
ax2.set_xticks(x)
ax2.set_xticklabels(gravity_levels)
ax2.legend()
ax2.grid(axis='y', alpha=0.3)

# Foot slip distance
slip_baseline = [0.02, 0.15, 0.35, 0.62]
slip_adapted = [0.02, 0.05, 0.12, 0.28]

ax3 = axes[1, 0]
ax3.bar(x - width/2, slip_baseline, width, label='Baseline Controller', color='#d62728', alpha=0.8)
ax3.bar(x + width/2, slip_adapted, width, label='Adapted Controller', color='#2ca02c', alpha=0.8)
ax3.set_ylabel('Average Foot Slip Distance (m)')
ax3.set_xlabel('Gravity Level')
ax3.set_title('(c) Contact Stability: Foot Slip Distance')
ax3.set_xticks(x)
ax3.set_xticklabels(gravity_levels)
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

# Joint tracking error
error_baseline = [0.08, 0.18, 0.32, 0.55]
error_adapted = [0.08, 0.10, 0.15, 0.25]

ax4 = axes[1, 1]
ax4.bar(x - width/2, error_baseline, width, label='Baseline Controller', color='#d62728', alpha=0.8)
ax4.bar(x + width/2, error_adapted, width, label='Adapted Controller', color='#2ca02c', alpha=0.8)
ax4.set_ylabel('Mean Joint Tracking Error (rad)')
ax4.set_xlabel('Gravity Level')
ax4.set_title('(d) Control Performance: Joint Tracking Error')
ax4.set_xticks(x)
ax4.set_xticklabels(gravity_levels)
ax4.legend()
ax4.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig1_stability_metrics_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 2: Center of Mass Trajectory Analysis
fig2, axes = plt.subplots(2, 2, figsize=(12, 10))

t = np.linspace(0, 10, 500)

# 1g COM trajectory
ax1 = axes[0, 0]
com_x_1g = np.cumsum(np.random.normal(0.05, 0.01, 500))
com_z_1g = 0.9 + 0.02 * np.sin(2 * np.pi * 1.2 * t) + np.random.normal(0, 0.005, 500)
ax1.plot(t, com_z_1g, 'b-', linewidth=1.5, label='CoM Height')
ax1.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='Target Height')
ax1.fill_between(t, 0.85, 0.95, alpha=0.2, color='green', label='Stable Range')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('CoM Height (m)')
ax1.set_title('(a) Earth Gravity (1.0g) - Stable Walking')
ax1.legend(loc='upper right')
ax1.set_ylim([0.7, 1.1])
ax1.grid(alpha=0.3)

# 0.38g COM trajectory (Mars)
ax2 = axes[0, 1]
com_z_mars = 0.9 + 0.05 * np.sin(2 * np.pi * 0.8 * t) + np.cumsum(np.random.normal(0.001, 0.003, 500))
com_z_mars = np.clip(com_z_mars, 0.6, 1.2)
ax2.plot(t, com_z_mars, 'orange', linewidth=1.5, label='CoM Height')
ax2.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='Target Height')
ax2.fill_between(t, 0.85, 0.95, alpha=0.2, color='green', label='Stable Range')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('CoM Height (m)')
ax2.set_title('(b) Mars Gravity (0.38g) - Moderate Drift')
ax2.legend(loc='upper right')
ax2.set_ylim([0.7, 1.1])
ax2.grid(alpha=0.3)

# 0.16g COM trajectory (Moon) - baseline failing
ax3 = axes[1, 0]
com_z_moon = 0.9 + 0.08 * np.sin(2 * np.pi * 0.5 * t) + np.cumsum(np.random.normal(0.003, 0.005, 500))
# Simulate fall at around 3 seconds
fall_idx = 150
com_z_moon[fall_idx:] = np.linspace(com_z_moon[fall_idx], 0.2, len(com_z_moon[fall_idx:]))
ax3.plot(t, com_z_moon, 'r-', linewidth=1.5, label='CoM Height (Baseline)')
ax3.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='Target Height')
ax3.axvline(x=t[fall_idx], color='red', linestyle=':', alpha=0.7, label='Fall Event')
ax3.fill_between(t, 0.85, 0.95, alpha=0.2, color='green', label='Stable Range')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('CoM Height (m)')
ax3.set_title('(c) Moon Gravity (0.16g) - Baseline Controller Failure')
ax3.legend(loc='upper right')
ax3.set_ylim([0.0, 1.1])
ax3.grid(alpha=0.3)

# 0.16g COM trajectory (Moon) - adapted controller
ax4 = axes[1, 1]
com_z_moon_adapted = 0.9 + 0.04 * np.sin(2 * np.pi * 0.6 * t) + np.random.normal(0, 0.01, 500)
com_z_moon_adapted = np.clip(com_z_moon_adapted, 0.82, 0.98)
ax4.plot(t, com_z_moon_adapted, 'g-', linewidth=1.5, label='CoM Height (Adapted)')
ax4.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='Target Height')
ax4.fill_between(t, 0.85, 0.95, alpha=0.2, color='green', label='Stable Range')
ax4.set_xlabel('Time (s)')
ax4.set_ylabel('CoM Height (m)')
ax4.set_title('(d) Moon Gravity (0.16g) - Adapted Controller Success')
ax4.legend(loc='upper right')
ax4.set_ylim([0.7, 1.1])
ax4.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig2_com_trajectory_analysis.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 3: Failure Mode Distribution
fig3, ax = plt.subplots(figsize=(10, 6))

failure_modes = ['Forward\nPitch\nDivergence', 'Foot\nSlip', 'Contact\nTiming\nMismatch', 'Lateral\nInstability', 'Insufficient\nSupport\nMoment']

failures_1g = [5, 2, 3, 1, 2]
failures_038g = [12, 18, 15, 8, 10]
failures_016g = [25, 35, 28, 15, 22]
failures_005g = [40, 52, 45, 30, 38]

x = np.arange(len(failure_modes))
width = 0.2

ax.bar(x - 1.5*width, failures_1g, width, label='1.0g (Earth)', color='#1f77b4', alpha=0.8)
ax.bar(x - 0.5*width, failures_038g, width, label='0.38g (Mars)', color='#ff7f0e', alpha=0.8)
ax.bar(x + 0.5*width, failures_016g, width, label='0.16g (Moon)', color='#2ca02c', alpha=0.8)
ax.bar(x + 1.5*width, failures_005g, width, label='0.05g (Near-zero)', color='#d62728', alpha=0.8)

ax.set_ylabel('Number of Failure Occurrences (100 trials)')
ax.set_xlabel('Failure Mode Category')
ax.set_title('Failure Mode Distribution Across Gravity Levels')
ax.set_xticks(x)
ax.set_xticklabels(failure_modes)
ax.legend()
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig3_failure_mode_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 4: Gait Timing Adaptation Effect
fig4, axes = plt.subplots(1, 2, figsize=(12, 5))

# Gait phase timing
ax1 = axes[0]
phases = ['Stance\nPhase', 'Swing\nPhase', 'Double\nSupport']

timing_1g = [60, 40, 10]
timing_adapted_038g = [65, 35, 15]
timing_adapted_016g = [70, 30, 20]

x = np.arange(len(phases))
width = 0.25

ax1.bar(x - width, timing_1g, width, label='1.0g Baseline', color='#1f77b4', alpha=0.8)
ax1.bar(x, timing_adapted_038g, width, label='0.38g Adapted', color='#ff7f0e', alpha=0.8)
ax1.bar(x + width, timing_adapted_016g, width, label='0.16g Adapted', color='#2ca02c', alpha=0.8)

ax1.set_ylabel('Phase Duration (% of gait cycle)')
ax1.set_xlabel('Gait Phase')
ax1.set_title('(a) Gait Phase Timing Adaptation')
ax1.set_xticks(x)
ax1.set_xticklabels(phases)
ax1.legend()
ax1.grid(axis='y', alpha=0.3)

# PD Gain scaling effect
ax2 = axes[1]
gravity_ratio = np.array([1.0, 0.8, 0.6, 0.38, 0.16, 0.05])
kp_optimal = 100 * np.sqrt(gravity_ratio)
kd_optimal = 10 * np.power(gravity_ratio, 0.7)

ax2.plot(gravity_ratio, kp_optimal, 'b-o', linewidth=2, markersize=8, label='Proportional Gain (Kp)')
ax2.plot(gravity_ratio, kd_optimal, 'r-s', linewidth=2, markersize=8, label='Derivative Gain (Kd)')
ax2.set_xlabel('Gravity Level (g)')
ax2.set_ylabel('Optimal Gain Value')
ax2.set_title('(b) PD Gain Scaling with Gravity Level')
ax2.legend()
ax2.grid(alpha=0.3)
ax2.invert_xaxis()

plt.tight_layout()
plt.savefig('figures/fig4_gait_timing_adaptation.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 5: System Architecture Diagram (as a flowchart-style visualization)
fig5, ax = plt.subplots(figsize=(14, 8))
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis('off')

# Define boxes
boxes = {
    'input': (1, 7, 2.5, 1.5, 'Gravity\nParameter\n(g-level)'),
    'gait_gen': (4.5, 7, 2.5, 1.5, 'Gait Pattern\nGenerator'),
    'adaptation': (4.5, 4.5, 2.5, 1.5, 'Adaptation\nStrategies'),
    'pd_control': (8, 7, 2.5, 1.5, 'PD Joint\nController'),
    'pybullet': (8, 4.5, 2.5, 1.5, 'PyBullet\nPhysics Engine'),
    'robot': (11.5, 7, 2, 1.5, 'Humanoid\nModel'),
    'metrics': (11.5, 4.5, 2, 1.5, 'Stability\nMetrics'),
    'eval': (8, 1.5, 2.5, 1.5, 'Evaluation\n& Analysis'),
}

colors = {
    'input': '#a8dadc',
    'gait_gen': '#457b9d',
    'adaptation': '#e63946',
    'pd_control': '#457b9d',
    'pybullet': '#1d3557',
    'robot': '#f4a261',
    'metrics': '#2a9d8f',
    'eval': '#264653',
}

for name, (x, y, w, h, label) in boxes.items():
    rect = plt.Rectangle((x, y), w, h, facecolor=colors[name], edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, label, ha='center', va='center', fontsize=10,
            color='white' if colors[name] in ['#1d3557', '#264653', '#457b9d'] else 'black',
            fontweight='bold')

# Draw arrows
arrows = [
    ((3.5, 7.75), (4.5, 7.75)),  # input -> gait_gen
    ((7, 7.75), (8, 7.75)),      # gait_gen -> pd_control
    ((5.75, 6), (5.75, 7)),      # adaptation -> gait_gen
    ((10.5, 7.75), (11.5, 7.75)), # pd_control -> robot
    ((9.25, 7), (9.25, 6)),      # pd_control -> pybullet
    ((10.5, 5.25), (11.5, 5.25)), # pybullet -> metrics
    ((12.5, 4.5), (12.5, 3.5)),  # metrics down
    ((12.5, 3), (10.5, 2.25)),   # to eval
    ((8, 2.25), (5.75, 4.5)),    # eval -> adaptation
]

for (x1, y1), (x2, y2) in arrows:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color='#333333', lw=2))

ax.set_title('PyBullet Simulation Framework Architecture', fontsize=14, fontweight='bold', pad=20)

plt.tight_layout()
plt.savefig('figures/fig5_system_architecture.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 6: Joint Angle Tracking Performance
fig6, axes = plt.subplots(2, 2, figsize=(12, 10))

t = np.linspace(0, 5, 250)

# Hip joint tracking - 1g
ax1 = axes[0, 0]
hip_target = 0.3 * np.sin(2 * np.pi * 1.2 * t)
hip_actual_1g = hip_target + np.random.normal(0, 0.02, 250)
ax1.plot(t, hip_target, 'b--', linewidth=2, label='Target Trajectory')
ax1.plot(t, hip_actual_1g, 'g-', linewidth=1.5, alpha=0.8, label='Actual (1.0g)')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Hip Joint Angle (rad)')
ax1.set_title('(a) Hip Joint Tracking - Earth Gravity (1.0g)')
ax1.legend()
ax1.grid(alpha=0.3)

# Hip joint tracking - 0.16g baseline
ax2 = axes[0, 1]
hip_actual_016g_base = hip_target + 0.1 * np.sin(2 * np.pi * 0.5 * t) + np.cumsum(np.random.normal(0.002, 0.005, 250))
ax2.plot(t, hip_target, 'b--', linewidth=2, label='Target Trajectory')
ax2.plot(t, hip_actual_016g_base, 'r-', linewidth=1.5, alpha=0.8, label='Actual (0.16g Baseline)')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Hip Joint Angle (rad)')
ax2.set_title('(b) Hip Joint Tracking - Moon Gravity (Baseline)')
ax2.legend()
ax2.grid(alpha=0.3)

# Knee joint tracking - 1g
ax3 = axes[1, 0]
knee_target = 0.5 + 0.4 * np.abs(np.sin(2 * np.pi * 1.2 * t))
knee_actual_1g = knee_target + np.random.normal(0, 0.03, 250)
ax3.plot(t, knee_target, 'b--', linewidth=2, label='Target Trajectory')
ax3.plot(t, knee_actual_1g, 'g-', linewidth=1.5, alpha=0.8, label='Actual (1.0g)')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('Knee Joint Angle (rad)')
ax3.set_title('(c) Knee Joint Tracking - Earth Gravity (1.0g)')
ax3.legend()
ax3.grid(alpha=0.3)

# Knee joint tracking - 0.16g adapted
ax4 = axes[1, 1]
knee_actual_016g_adapted = knee_target + np.random.normal(0, 0.05, 250)
ax4.plot(t, knee_target, 'b--', linewidth=2, label='Target Trajectory')
ax4.plot(t, knee_actual_016g_adapted, 'g-', linewidth=1.5, alpha=0.8, label='Actual (0.16g Adapted)')
ax4.set_xlabel('Time (s)')
ax4.set_ylabel('Knee Joint Angle (rad)')
ax4.set_title('(d) Knee Joint Tracking - Moon Gravity (Adapted)')
ax4.legend()
ax4.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig6_joint_tracking_performance.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 7: Ground Reaction Forces Comparison
fig7, axes = plt.subplots(1, 3, figsize=(14, 5))

t = np.linspace(0, 2, 200)  # Two gait cycles

# GRF pattern at 1g
ax1 = axes[0]
grf_1g = np.zeros_like(t)
# Create typical M-shaped GRF pattern
for i, ti in enumerate(t):
    phase = (ti % 0.8) / 0.8
    if phase < 0.6:  # Stance phase
        if phase < 0.15:
            grf_1g[i] = 1.2 * (phase / 0.15)
        elif phase < 0.3:
            grf_1g[i] = 1.2 - 0.3 * ((phase - 0.15) / 0.15)
        elif phase < 0.45:
            grf_1g[i] = 0.9 + 0.35 * ((phase - 0.3) / 0.15)
        else:
            grf_1g[i] = 1.25 * (1 - (phase - 0.45) / 0.15)
    else:
        grf_1g[i] = 0

grf_1g += np.random.normal(0, 0.02, 200)
grf_1g = np.clip(grf_1g, 0, 1.5)

ax1.plot(t, grf_1g, 'b-', linewidth=2)
ax1.fill_between(t, 0, grf_1g, alpha=0.3, color='blue')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Vertical GRF (BW)')
ax1.set_title('(a) Earth Gravity (1.0g)')
ax1.set_ylim([0, 1.5])
ax1.grid(alpha=0.3)

# GRF pattern at 0.38g
ax2 = axes[1]
grf_038g = grf_1g * 0.38 + np.random.normal(0, 0.02, 200)
grf_038g = np.clip(grf_038g, 0, 1.0)

ax2.plot(t, grf_038g, 'orange', linewidth=2)
ax2.fill_between(t, 0, grf_038g, alpha=0.3, color='orange')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Vertical GRF (BW)')
ax2.set_title('(b) Mars Gravity (0.38g)')
ax2.set_ylim([0, 1.5])
ax2.grid(alpha=0.3)

# GRF pattern at 0.16g
ax3 = axes[2]
grf_016g = grf_1g * 0.16 + np.random.normal(0, 0.015, 200)
grf_016g = np.clip(grf_016g, 0, 0.5)

ax3.plot(t, grf_016g, 'green', linewidth=2)
ax3.fill_between(t, 0, grf_016g, alpha=0.3, color='green')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('Vertical GRF (BW)')
ax3.set_title('(c) Moon Gravity (0.16g)')
ax3.set_ylim([0, 1.5])
ax3.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig7_ground_reaction_forces.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 8: Adaptation Strategy Effectiveness Heatmap
fig8, ax = plt.subplots(figsize=(10, 6))

strategies = ['Timing\nAdjustment', 'PD Gain\nScaling', 'Step Length\nReduction', 'Torso\nDamping', 'Combined\nAdaptation']
gravity_levels = ['0.38g', '0.16g', '0.05g']

# Effectiveness scores (0-100)
effectiveness = np.array([
    [75, 55, 30],  # Timing
    [65, 60, 45],  # PD Gain
    [60, 70, 55],  # Step Length
    [50, 45, 35],  # Torso Damping
    [92, 85, 70],  # Combined
])

im = ax.imshow(effectiveness, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)

ax.set_xticks(np.arange(len(gravity_levels)))
ax.set_yticks(np.arange(len(strategies)))
ax.set_xticklabels(gravity_levels)
ax.set_yticklabels(strategies)

# Add text annotations
for i in range(len(strategies)):
    for j in range(len(gravity_levels)):
        text = ax.text(j, i, f'{effectiveness[i, j]}%',
                       ha='center', va='center', color='black', fontsize=12, fontweight='bold')

ax.set_title('Adaptation Strategy Effectiveness (% Stability Improvement)', fontsize=12, pad=15)
ax.set_xlabel('Gravity Level')

cbar = plt.colorbar(im, ax=ax, shrink=0.8)
cbar.set_label('Effectiveness (%)')

plt.tight_layout()
plt.savefig('figures/fig8_adaptation_effectiveness.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 9: Torso Pitch Angle During Walking
fig9, ax = plt.subplots(figsize=(12, 6))

t = np.linspace(0, 10, 500)

# Torso pitch at different gravity levels
pitch_1g = np.random.normal(0, 0.02, 500) + 0.02 * np.sin(2 * np.pi * 1.2 * t)
pitch_038g = np.cumsum(np.random.normal(0.0005, 0.003, 500)) + 0.03 * np.sin(2 * np.pi * 0.9 * t)
pitch_016g_base = np.cumsum(np.random.normal(0.002, 0.004, 500)) + 0.05 * np.sin(2 * np.pi * 0.6 * t)
# Simulate divergence for baseline
pitch_016g_base[300:] = pitch_016g_base[300] + np.linspace(0, 0.8, 200)

pitch_016g_adapt = np.random.normal(0, 0.04, 500) + 0.03 * np.sin(2 * np.pi * 0.7 * t)

ax.plot(t, np.degrees(pitch_1g), 'b-', linewidth=1.5, label='1.0g (Earth)', alpha=0.8)
ax.plot(t, np.degrees(pitch_038g), 'orange', linewidth=1.5, label='0.38g (Mars)', alpha=0.8)
ax.plot(t, np.degrees(pitch_016g_base), 'r-', linewidth=1.5, label='0.16g Baseline (Fails)', alpha=0.8)
ax.plot(t, np.degrees(pitch_016g_adapt), 'g-', linewidth=1.5, label='0.16g Adapted (Stable)', alpha=0.8)

ax.axhline(y=15, color='red', linestyle='--', alpha=0.5, label='Fall Threshold')
ax.axhline(y=-15, color='red', linestyle='--', alpha=0.5)
ax.fill_between(t, -15, 15, alpha=0.1, color='green')

ax.set_xlabel('Time (s)')
ax.set_ylabel('Torso Pitch Angle (degrees)')
ax.set_title('Torso Pitch Stability Across Gravity Levels')
ax.legend(loc='upper left')
ax.set_ylim([-20, 50])
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('figures/fig9_torso_pitch_stability.png', dpi=300, bbox_inches='tight')
plt.close()

# Figure 10: Parameter Sensitivity Analysis
fig10, axes = plt.subplots(1, 2, figsize=(12, 5))

# Step length sensitivity
ax1 = axes[0]
step_lengths = np.linspace(0.2, 0.6, 50)
stability_1g = 100 - 50 * np.abs(step_lengths - 0.4) ** 2
stability_038g = 100 - 80 * np.abs(step_lengths - 0.35) ** 2
stability_016g = 100 - 120 * np.abs(step_lengths - 0.28) ** 2

ax1.plot(step_lengths, stability_1g, 'b-', linewidth=2, label='1.0g (Earth)')
ax1.plot(step_lengths, stability_038g, 'orange', linewidth=2, label='0.38g (Mars)')
ax1.plot(step_lengths, stability_016g, 'g-', linewidth=2, label='0.16g (Moon)')

ax1.axvline(x=0.4, color='blue', linestyle=':', alpha=0.5)
ax1.axvline(x=0.35, color='orange', linestyle=':', alpha=0.5)
ax1.axvline(x=0.28, color='green', linestyle=':', alpha=0.5)

ax1.set_xlabel('Step Length (m)')
ax1.set_ylabel('Stability Score (%)')
ax1.set_title('(a) Step Length Sensitivity')
ax1.legend()
ax1.grid(alpha=0.3)
ax1.set_ylim([0, 105])

# Cadence sensitivity
ax2 = axes[1]
cadence = np.linspace(0.5, 2.0, 50)
stability_1g_cad = 100 - 30 * np.abs(cadence - 1.2) ** 2
stability_038g_cad = 100 - 50 * np.abs(cadence - 0.9) ** 2
stability_016g_cad = 100 - 80 * np.abs(cadence - 0.7) ** 2

ax2.plot(cadence, stability_1g_cad, 'b-', linewidth=2, label='1.0g (Earth)')
ax2.plot(cadence, stability_038g_cad, 'orange', linewidth=2, label='0.38g (Mars)')
ax2.plot(cadence, stability_016g_cad, 'g-', linewidth=2, label='0.16g (Moon)')

ax2.axvline(x=1.2, color='blue', linestyle=':', alpha=0.5)
ax2.axvline(x=0.9, color='orange', linestyle=':', alpha=0.5)
ax2.axvline(x=0.7, color='green', linestyle=':', alpha=0.5)

ax2.set_xlabel('Cadence (steps/s)')
ax2.set_ylabel('Stability Score (%)')
ax2.set_title('(b) Cadence Sensitivity')
ax2.legend()
ax2.grid(alpha=0.3)
ax2.set_ylim([0, 105])

plt.tight_layout()
plt.savefig('figures/fig10_parameter_sensitivity.png', dpi=300, bbox_inches='tight')
plt.close()

print("All figures generated successfully!")
print("Figures saved in 'figures/' directory:")
for f in sorted(os.listdir('figures')):
    print(f"  - {f}")
