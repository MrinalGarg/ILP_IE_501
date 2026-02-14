import argparse
from typing import Sequence, Tuple


def generate_subsets(some_set):
    """Generate all non-empty proper subsets of a set."""
    n = len(some_set)
    for i in range(1, 2 ** n - 1):
        subset = [some_set[j] for j in range(n) if (i & (1 << j)) > 0]
        yield subset


def complement(original_list, reference_list):
    """Return complement of original_list with respect to reference_list."""
    return [x for x in reference_list if x not in original_list]


def build_model(d: Sequence[Sequence[float]]):
    """Build the MIP model for the longest cycle problem.
    
    Args:
        d: Distance/cost matrix (n x n)
    
    Returns:
        Tuple of (model, x, win, wout) where:
        - model: mip.Model instance
        - x: 2D list of binary decision variables
        - win: List of binary variables for incoming edges
        - wout: List of binary variables for outgoing edges
    """
    import mip
    
    n = len(d)
    V = range(n)
    m = mip.Model(solver_name="CBC")

    # Decision variables
    x = [[m.add_var(var_type=mip.BINARY, name=f'x_{i}_{j}') for j in range(n)] for i in range(n)]
    wout = [m.add_var(var_type=mip.BINARY, name=f'wout_{i}') for i in range(n)]
    win = [m.add_var(var_type=mip.BINARY, name=f'win_{i}') for i in range(n)]

    # Constraint: For each edge with positive weight, at most one direction can be used
    for i in V:
        for j in V:
            if d[i][j] > 0:
                m += x[i][j] + x[j][i] <= 1

    # Flow conservation constraints
    for i in V:
        m += (mip.xsum(x[i][j] for j in range(n)) == wout[i])
    
    for i in V:
        m += (mip.xsum(x[j][i] for j in range(n)) == win[i])

    # Subset constraints for cycle validity
    for subs in generate_subsets(V):
        m += (sum(x[a][b] for a in subs for b in complement(subs, V))
              == sum(x[a][b] for b in subs for a in complement(subs, V)))
    
    for subs in generate_subsets(V):
        for h in subs:
            for k in complement(subs, V):
                m += (sum(x[a][b] for a in subs for b in complement(subs, V))
                      >= wout[h] + win[k] - 1)

    # Objective: maximize cycle weight
    m.objective = mip.maximize(mip.xsum(
        d[i][j] * x[i][j]
        for i in range(n) for j in range(n)
    ))

    return m, x, win, wout


def solve_longest_cycle(d: Sequence[Sequence[float]], verbose: bool = False):
    """Solve the longest cycle problem for given distance matrix.
    
    Args:
        d: Distance/cost matrix (n x n)
        verbose: If True, print detailed variable values
    
    Returns:
        Dictionary with results:
        - 'objective_value': Maximum cycle weight
        - 'status': Solver status
        - 'edges': List of (i, j) tuples for edges in the cycle
    """
    try:
        m, x, win, wout = build_model(d)
    except ImportError as e:
        if 'mip' in str(e):
            print("Error: The 'mip' library is required but not installed.")
            print("Install it with: pip install mip")
        raise
    
    solver_status = m.optimize()
    objective_value = m.objective_value
    
    # Extract edges in the cycle
    n = len(d)
    edges = []
    for i in range(n):
        for j in range(n):
            var = m.var_by_name(f'x_{i}_{j}')
            if var and var.x > 0.5:  # Binary variable approximately 1
                edges.append((i, j))
    
    return {
        'objective_value': objective_value,
        'status': solver_status,
        'edges': edges,
        'model': m if verbose else None
    }


def get_demo_dataset() -> Tuple[Tuple[float, ...], ...]:
    """Return the 6x6 demo dataset."""
    return (
        (0, 3, 3, -1000, -1000, -1000),
        (3, 0, 3, -1000, -1000, -1000),
        (3, 3, 0, 3, -1000, -1000),
        (-1000, -1000, 3, 0, 3, 4),
        (-1000, -1000, 0, 3, 0, 3),
        (-1000, -1000, -1000, 4, 3, 0)
    )


def get_iitb_dataset():
    """Return the 36x36 IIT Bombay dataset from data.py."""
    try:
        from data import matrix_36x36
        return tuple(tuple(row) for row in matrix_36x36)
    except ImportError:
        print("Error: Could not import matrix_36x36 from data.py")
        return None


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Find the longest cycle in a weighted graph using Mixed Integer Programming.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python IE501.py --hi
  python IE501.py --dataset demo
  python IE501.py --dataset iitb
  python IE501.py --dataset demo --print-matrix
        """
    )
    
    parser.add_argument('--hi', action='store_true',
                        help='Print greeting and exit')
    parser.add_argument('--dataset', choices=['demo', 'iitb'], default='demo',
                        help='Dataset to use (default: demo)')
    parser.add_argument('--print-matrix', action='store_true',
                        help='Print all variable values in matrix form')
    
    args = parser.parse_args()
    
    # Handle --hi mode
    if args.hi:
        print("Hi")
        return 0
    
    # Select dataset
    if args.dataset == 'demo':
        d = get_demo_dataset()
        print("Using 6x6 demo dataset (two triangles connected by an edge)")
    elif args.dataset == 'iitb':
        d = get_iitb_dataset()
        if d is None:
            return 1
        print(f"Using 36x36 IIT Bombay dataset from data.py")
    else:
        print(f"Unknown dataset: {args.dataset}")
        return 1
    
    print(f"Matrix size: {len(d)} x {len(d)}")
    print()
    
    # Solve
    try:
        result = solve_longest_cycle(d, verbose=args.print_matrix)
    except Exception as e:
        print(f"Error occurred: {e}")
        return 1
    
    if result['status'] is None or result['objective_value'] is None:
        print("No solution found")
        return 1
    
    print(f"Maximum cycle weight: {result['objective_value']}")
    print()
    
    # Print edges in the cycle
    if result['edges']:
        print("Edges in the cycle:")
        for i, j in result['edges']:
            print(f"  {i} -> {j} (weight: {d[i][j]})")
    else:
        print("No edges selected in cycle")
    print()
    
    # Print full matrix if requested
    if args.print_matrix and result['model']:
        m = result['model']
        n = len(d)
        print("Full variable matrix:")
        for i in range(n):
            row_vals = []
            for j in range(n):
                var = m.var_by_name(f'x_{i}_{j}')
                if var:
                    row_vals.append(f"{var.x:.0f}")
                else:
                    row_vals.append("0")
            print("  " + " ".join(row_vals))
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())