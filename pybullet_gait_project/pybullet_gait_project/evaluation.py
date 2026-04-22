"""
Evaluation and Analysis Module for Humanoid Gait Simulation
Generates metrics, plots, and analysis for gravity adaptation experiments

Author: Student Project - COMP6013
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import os
from glob import glob
import json


class GaitEvaluator:
    """
    Evaluates gait simulation results and generates analysis figures.
    """

    def __init__(self, log_directory='logs'):
        self.log_directory = log_directory
        self.results = {}
        self.figure_dir = 'figures'
        os.makedirs(self.figure_dir, exist_ok=True)

    def load_logs(self):
        """Load all log files from the log directory."""
        log_files = glob(os.path.join(self.log_directory, '*.csv'))

        for log_file in log_files:
            df = pd.read_csv(log_file)
            filename = os.path.basename(log_file)

            # Parse gravity level from filename
            parts = filename.split('_')
            gravity = float(parts[2].replace('g', ''))

            if gravity not in self.results:
                self.results[gravity] = []
            self.results[gravity].append(df)

        print(f"Loaded {len(log_files)} log files")
        return self.results

    def compute_stability_metrics(self, df):
        """
        Compute stability metrics from a log dataframe.

        Args:
            df: Pandas DataFrame with simulation logs

        Returns:
            dict: Computed metrics
        """
        metrics = {
            'total_time': df['time'].max(),
            'steps_completed': df['step_count'].max(),
            'mean_com_height': df['com_height'].mean(),
            'std_com_height': df['com_height'].std(),
            'max_pitch': df['pitch'].abs().max(),
            'max_roll': df['roll'].abs().max(),
            'mean_left_slip': df['left_slip'].mean(),
            'mean_right_slip': df['right_slip'].mean(),
            'fall_detected': df['fallen'].any()
        }
        return metrics

    def compare_gravity_levels(self):
        """Compare stability metrics across gravity levels."""
        comparison = {}

        for gravity, log_list in self.results.items():
            metrics_list = []
            for df in log_list:
                metrics = self.compute_stability_metrics(df)
                metrics_list.append(metrics)

            # Average metrics across runs
            avg_metrics = {}
            for key in metrics_list[0].keys():
                if key != 'fall_detected':
                    avg_metrics[key] = np.mean([m[key] for m in metrics_list])
                else:
                    avg_metrics[key] = any([m[key] for m in metrics_list])

            comparison[gravity] = avg_metrics

        return comparison

    def plot_stability_comparison(self, baseline_results, adapted_results):
        """
        Generate stability comparison plots.

        Args:
            baseline_results: Dict of metrics without adaptation
            adapted_results: Dict of metrics with adaptation
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))

        gravity_levels = sorted(baseline_results.keys())
        x = np.arange(len(gravity_levels))
        width = 0.35

        labels = [f"{g}g" for g in gravity_levels]

        # Steps completed
        ax1 = axes[0, 0]
        steps_base = [baseline_results[g]['steps_completed'] for g in gravity_levels]
        steps_adapt = [adapted_results[g]['steps_completed'] for g in gravity_levels]

        ax1.bar(x - width/2, steps_base, width, label='Baseline', color='#d62728')
        ax1.bar(x + width/2, steps_adapt, width, label='Adapted', color='#2ca02c')
        ax1.set_ylabel('Steps Completed')
        ax1.set_xlabel('Gravity Level')
        ax1.set_title('(a) Walking Stability: Steps Completed')
        ax1.set_xticks(x)
        ax1.set_xticklabels(labels)
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)

        # Duration
        ax2 = axes[0, 1]
        time_base = [baseline_results[g]['total_time'] for g in gravity_levels]
        time_adapt = [adapted_results[g]['total_time'] for g in gravity_levels]

        ax2.bar(x - width/2, time_base, width, label='Baseline', color='#d62728')
        ax2.bar(x + width/2, time_adapt, width, label='Adapted', color='#2ca02c')
        ax2.set_ylabel('Duration (s)')
        ax2.set_xlabel('Gravity Level')
        ax2.set_title('(b) Walking Duration Before Fall')
        ax2.set_xticks(x)
        ax2.set_xticklabels(labels)
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)

        # Foot slip
        ax3 = axes[1, 0]
        slip_base = [(baseline_results[g]['mean_left_slip'] + baseline_results[g]['mean_right_slip'])/2
                     for g in gravity_levels]
        slip_adapt = [(adapted_results[g]['mean_left_slip'] + adapted_results[g]['mean_right_slip'])/2
                      for g in gravity_levels]

        ax3.bar(x - width/2, slip_base, width, label='Baseline', color='#d62728')
        ax3.bar(x + width/2, slip_adapt, width, label='Adapted', color='#2ca02c')
        ax3.set_ylabel('Average Foot Slip (m)')
        ax3.set_xlabel('Gravity Level')
        ax3.set_title('(c) Contact Stability: Foot Slip')
        ax3.set_xticks(x)
        ax3.set_xticklabels(labels)
        ax3.legend()
        ax3.grid(axis='y', alpha=0.3)

        # Pitch stability
        ax4 = axes[1, 1]
        pitch_base = [baseline_results[g]['max_pitch'] for g in gravity_levels]
        pitch_adapt = [adapted_results[g]['max_pitch'] for g in gravity_levels]

        ax4.bar(x - width/2, pitch_base, width, label='Baseline', color='#d62728')
        ax4.bar(x + width/2, pitch_adapt, width, label='Adapted', color='#2ca02c')
        ax4.set_ylabel('Max Pitch Angle (deg)')
        ax4.set_xlabel('Gravity Level')
        ax4.set_title('(d) Postural Stability: Max Pitch')
        ax4.set_xticks(x)
        ax4.set_xticklabels(labels)
        ax4.legend()
        ax4.grid(axis='y', alpha=0.3)

        plt.tight_layout()
        plt.savefig(os.path.join(self.figure_dir, 'stability_comparison.png'), dpi=300)
        plt.close()

        print(f"Saved stability comparison plot to {self.figure_dir}/stability_comparison.png")

    def plot_com_trajectory(self, gravity_level, df):
        """Plot center of mass trajectory over time."""
        fig, axes = plt.subplots(2, 1, figsize=(12, 8))

        t = df['time']

        # CoM height
        ax1 = axes[0]
        ax1.plot(t, df['com_height'], 'b-', linewidth=1.5, label='CoM Height')
        ax1.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='Target Height')
        ax1.fill_between(t, 0.85, 0.95, alpha=0.2, color='green', label='Stable Range')
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('CoM Height (m)')
        ax1.set_title(f'Center of Mass Height - {gravity_level}g')
        ax1.legend()
        ax1.grid(alpha=0.3)

        # Pitch angle
        ax2 = axes[1]
        ax2.plot(t, df['pitch'], 'r-', linewidth=1.5, label='Pitch Angle')
        ax2.axhline(y=15, color='red', linestyle='--', alpha=0.5, label='Fall Threshold')
        ax2.axhline(y=-15, color='red', linestyle='--', alpha=0.5)
        ax2.fill_between(t, -15, 15, alpha=0.1, color='green')
        ax2.set_xlabel('Time (s)')
        ax2.set_ylabel('Pitch Angle (deg)')
        ax2.set_title(f'Torso Pitch Angle - {gravity_level}g')
        ax2.legend()
        ax2.grid(alpha=0.3)

        plt.tight_layout()
        filename = f'com_trajectory_{gravity_level}g.png'
        plt.savefig(os.path.join(self.figure_dir, filename), dpi=300)
        plt.close()

        print(f"Saved CoM trajectory plot to {self.figure_dir}/{filename}")

    def generate_summary_report(self, comparison):
        """Generate a text summary report of the analysis."""
        report = []
        report.append("=" * 60)
        report.append("GAIT SIMULATION ANALYSIS REPORT")
        report.append("=" * 60)
        report.append("")

        for gravity in sorted(comparison.keys()):
            metrics = comparison[gravity]
            report.append(f"Gravity Level: {gravity}g")
            report.append("-" * 40)
            report.append(f"  Duration: {metrics['total_time']:.2f} s")
            report.append(f"  Steps completed: {metrics['steps_completed']}")
            report.append(f"  Mean CoM height: {metrics['mean_com_height']:.3f} m")
            report.append(f"  CoM height std: {metrics['std_com_height']:.4f} m")
            report.append(f"  Max pitch angle: {metrics['max_pitch']:.1f} deg")
            report.append(f"  Max roll angle: {metrics['max_roll']:.1f} deg")
            report.append(f"  Mean foot slip: {(metrics['mean_left_slip']+metrics['mean_right_slip'])/2:.4f}")
            report.append(f"  Fall detected: {metrics['fall_detected']}")
            report.append("")

        report_text = "\n".join(report)

        # Save report
        report_file = os.path.join(self.figure_dir, 'analysis_report.txt')
        with open(report_file, 'w') as f:
            f.write(report_text)

        print(report_text)
        print(f"\nReport saved to {report_file}")

        return report_text


def generate_simulated_analysis():
    """
    Generate analysis figures using simulated data.
    This is used when actual simulation logs are not available.
    """
    print("Generating analysis figures with simulated data...")

    # Import the figure generation script
    import generate_figures

    print("Analysis figures generated successfully!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Gait Simulation Evaluation')
    parser.add_argument('--log-dir', type=str, default='logs',
                        help='Directory containing log files')
    parser.add_argument('--simulated', action='store_true',
                        help='Generate figures with simulated data')

    args = parser.parse_args()

    if args.simulated:
        generate_simulated_analysis()
    else:
        evaluator = GaitEvaluator(log_directory=args.log_dir)
        evaluator.load_logs()
        comparison = evaluator.compare_gravity_levels()
        evaluator.generate_summary_report(comparison)
