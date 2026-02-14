# Longest Route Finder

This is a project for finding a closed circuit (not necessarily Hamiltonian) in a graph with weighted edges which has the maximum sum of weights of its edges. The code uses the **mip** Python library and **CBC** solver for Mixed Integer Programming.

## Installation

### Requirements
- Python 3.7+
- The `mip` library (Mixed Integer Programming)

### Install dependencies
```bash
pip install mip
```

This will install the Python-MIP library along with the CBC solver.

### Verify installation
```bash
python verify_env.py
```

Or check only the mip version:
```bash
python -c "import mip; print('mip version:', mip.__version__)"
```

## Quick Start

### Greeting mode (requires no dependencies)
```bash
python IE501.py --hi
```

### Run with demo dataset (6x6 matrix)
```bash
python IE501.py --dataset demo
```

### Run with IIT Bombay dataset (36x36 matrix)
```bash
python IE501.py --dataset iitb
```

### Show all variable values
```bash
python IE501.py --dataset demo --print-matrix
```

## Command Line Options

- `--hi`: Print greeting and exit (useful for testing the installation)
- `--dataset {demo,iitb}`: Select dataset (default: demo)
  - `demo`: A classic 6x6 example with two triangles connected by an edge
  - `iitb`: 36x36 map of IIT Bombay campus (requires data.py)
- `--print-matrix`: Print all variable values in matrix form after solving

## Input Format

The data is provided as a 2-D matrix of size n×n where:
- `n` represents the total number of nodes
- Each entry `d[i][j]` contains the weight of the edge between nodes i and j
- If an edge is not present, use a large negative value with modulus greater than the sum of all valid weights (e.g., -1000 or -11000)

## Output

The solver outputs:
1. Standard CBC solver progress information
2. The maximum sum of weights achievable on the optimized cycle
3. A list of edges in the cycle with their weights
4. (Optional) The full variable matrix showing which edges are selected (1) or not (0)

## Datasets

### Demo Dataset (Default)
A 6x6 matrix representing a graph that is essentially two triangles connected by a single edge. The solver correctly identifies the triangle with greater sum as the optimal cycle.

### IIT Bombay Dataset
A 36x36 matrix stored in `data.py` containing weights for the IIT Bombay campus map.

## Performance Note

The number of constraints grows exponentially with the number of nodes. Therefore, computation time increases sharply with larger datasets:
- Demo (6x6): Solves in seconds
- IIT Bombay (36x36): May take significantly longer

## Implementation Details

The project uses a mixed integer programming formulation with:
- Binary decision variables for edge selection
- Flow conservation constraints
- Subset elimination constraints to prevent subtours
- Objective: maximize total cycle weight