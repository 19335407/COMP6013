# PyBullet Humanoid Gait Simulation for Reduced-Gravity Environments

## Project Overview

This project implements a physics-based simulation pipeline for testing humanoid robot walking stability across different gravity conditions (Earth 1g, Mars 0.38g, Moon 0.16g, and near-zero gravity).

The simulation uses PyBullet physics engine and PyCharm IDE for development.

## Project Structure

```
pybullet_gait_project/
├── gait_controller.py      # Main gait controller with PD control
├── evaluation.py           # Analysis and evaluation module
├── generate_figures.py     # Figure generation for thesis
├── run_experiments.py      # Batch experiment runner
├── config/
│   └── experiment_config.json   # Experiment parameters
├── models/
│   └── simple_humanoid.urdf     # Robot URDF model
├── figures/                # Generated figures (output)
├── logs/                   # Simulation logs (output)
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Installation

1. Clone or download the repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Running a Single Simulation

```bash
# Run with Earth gravity (1g) with GUI
python gait_controller.py --gravity 1.0

# Run with Moon gravity (0.16g) without GUI
python gait_controller.py --gravity 0.16 --no-gui

# Run without gravity adaptation
python gait_controller.py --gravity 0.38 --no-adapt
```

### Running Comparison Experiments

```bash
# Compare all gravity levels
python gait_controller.py --compare

# Or use the batch runner
python run_experiments.py
```

### Generating Analysis Figures

```bash
# Generate all thesis figures
python generate_figures.py

# Or with evaluation module
python evaluation.py --simulated
```

## Command Line Arguments

- `--gravity`: Gravity level (1.0=Earth, 0.38=Mars, 0.16=Moon, 0.05=Near-zero)
- `--duration`: Simulation duration in seconds (default: 10.0)
- `--no-adapt`: Disable gravity adaptation strategies
- `--no-gui`: Run without visualization
- `--compare`: Run comparison across multiple gravity levels

## Key Components

### Gait Controller (`gait_controller.py`)
- Parameterised gait pattern generator
- PD joint control implementation
- Gravity adaptation strategies:
  - Timing adjustment
  - PD gain scaling
  - Step length modification

### Robot Model (`models/simple_humanoid.urdf`)
- Simplified humanoid lower-body model
- Pelvis, torso, and two legs with hip, knee, and ankle joints
- Suitable for sagittal-plane walking analysis

### Evaluation (`evaluation.py`)
- Stability metrics computation
- Comparison across gravity levels
- Plot generation for analysis

## Adaptation Strategies

The controller implements several adaptation strategies for reduced gravity:

1. **Timing Adjustment**: Reduces cadence proportionally to sqrt(gravity)
2. **PD Gain Scaling**: Scales Kp by sqrt(gravity), Kd by gravity^0.7
3. **Step Length Reduction**: Reduces step length for gravity < 0.5g
4. **Stance Ratio Increase**: Extends stance phase for better stability

## Output

### Logs
Simulation logs are saved to `logs/` directory in CSV format containing:
- Time stamps
- CoM position
- Joint angles
- Pitch/roll angles
- Contact states
- Slip measurements

### Figures
Generated figures are saved to `figures/` directory:
- Stability metrics comparison
- CoM trajectory analysis
- Failure mode distribution
- Adaptation effectiveness heatmap

## Dependencies

- Python 3.8+
- PyBullet 3.2.5+
- NumPy
- Matplotlib
- Pandas

## Author

Student Project - COMP6013
Oxford Brookes University

## License

This project is for academic purposes.
