"""
Batch Experiment Runner for Humanoid Gait Simulation
Runs systematic experiments across gravity levels and adaptation settings

Author: Student Project - COMP6013
"""

import os
import json
import time
from datetime import datetime
from gait_controller import GaitController, run_gravity_comparison


def load_config(config_file='config/experiment_config.json'):
    """Load experiment configuration from JSON file."""
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    else:
        # Default configuration
        return {
            'gravity_levels': [1.0, 0.38, 0.16, 0.05],
            'duration': 10.0,
            'num_trials': 3,
            'gui': False
        }


def run_single_experiment(gravity, duration, adapt, trial_num):
    """Run a single experiment trial."""
    print(f"\n--- Trial {trial_num}: gravity={gravity}g, adapt={adapt} ---")

    controller = GaitController(gravity_level=gravity, gui=False)
    result = controller.run_simulation(duration=duration, adapt=adapt)
    controller.cleanup()

    return result


def run_batch_experiments(config=None):
    """Run batch experiments according to configuration."""
    if config is None:
        config = load_config()

    gravity_levels = config['gravity_levels']
    duration = config['duration']
    num_trials = config.get('num_trials', 1)

    all_results = []
    start_time = time.time()

    print("=" * 60)
    print("BATCH EXPERIMENT RUNNER")
    print("=" * 60)
    print(f"Gravity levels: {gravity_levels}")
    print(f"Duration: {duration}s")
    print(f"Trials per condition: {num_trials}")
    print("=" * 60)

    for gravity in gravity_levels:
        for trial in range(1, num_trials + 1):
            # Baseline (no adaptation)
            result = run_single_experiment(gravity, duration, adapt=False, trial_num=trial)
            result['condition'] = 'baseline'
            result['trial'] = trial
            all_results.append(result)

            # Adapted
            result = run_single_experiment(gravity, duration, adapt=True, trial_num=trial)
            result['condition'] = 'adapted'
            result['trial'] = trial
            all_results.append(result)

    elapsed_time = time.time() - start_time

    # Print summary
    print("\n" + "=" * 60)
    print("EXPERIMENT SUMMARY")
    print("=" * 60)
    print(f"Total experiments: {len(all_results)}")
    print(f"Total time: {elapsed_time:.1f} seconds")
    print()

    # Group by gravity and condition
    summary = {}
    for r in all_results:
        key = (r['gravity_level'], r['condition'])
        if key not in summary:
            summary[key] = []
        summary[key].append(r)

    print(f"{'Gravity':<10} {'Condition':<12} {'Avg Duration':<15} {'Avg Steps':<10}")
    print("-" * 60)

    for (gravity, condition), results in sorted(summary.items()):
        avg_duration = sum(r['duration'] for r in results) / len(results)
        avg_steps = sum(r['steps_completed'] for r in results) / len(results)
        print(f"{gravity:<10} {condition:<12} {avg_duration:<15.2f} {avg_steps:<10.1f}")

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"logs/batch_results_{timestamp}.json"
    os.makedirs('logs', exist_ok=True)

    # Convert results for JSON serialization
    json_results = []
    for r in all_results:
        json_r = {k: v for k, v in r.items() if k != 'final_stability'}
        if 'final_stability' in r:
            json_r['final_stability'] = {
                k: (bool(v) if isinstance(v, (bool, type(None))) else float(v) if v is not None else None)
                for k, v in r['final_stability'].items()
            }
        json_results.append(json_r)

    with open(results_file, 'w') as f:
        json.dump(json_results, f, indent=2)

    print(f"\nResults saved to {results_file}")

    return all_results


def quick_test():
    """Run a quick test to verify the setup."""
    print("Running quick test...")

    controller = GaitController(gravity_level=1.0, gui=True)
    result = controller.run_simulation(duration=5.0, adapt=True)
    controller.cleanup()

    print(f"\nQuick test result: {result['steps_completed']} steps in {result['duration']:.2f}s")

    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Batch Experiment Runner')
    parser.add_argument('--config', type=str, default='config/experiment_config.json',
                        help='Path to configuration file')
    parser.add_argument('--quick', action='store_true',
                        help='Run quick test only')
    parser.add_argument('--compare', action='store_true',
                        help='Run gravity comparison')

    args = parser.parse_args()

    if args.quick:
        quick_test()
    elif args.compare:
        run_gravity_comparison()
    else:
        config = load_config(args.config)
        run_batch_experiments(config)
