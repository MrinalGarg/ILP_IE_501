#!/usr/bin/env python3
"""Verify that the IE501 project environment is correctly set up."""

import sys

def check_mip():
    """Check if mip library is installed."""
    try:
        import mip
        print(f"✓ mip is installed (version: {mip.__version__})")
        return True
    except ImportError:
        print("✗ mip is NOT installed")
        print("  Install with: pip install mip")
        return False

def check_data():
    """Check if data.py can be imported."""
    try:
        from data import matrix_36x36
        print(f"✓ data.py is accessible (36x36 matrix)")
        return True
    except ImportError as e:
        print(f"✗ data.py is NOT accessible: {e}")
        return False
    except Exception as e:
        print(f"✗ data.py has errors: {e}")
        return False

def check_ie501_module():
    """Check if IE501.py can be imported."""
    try:
        import IE501
        print("✓ IE501.py is importable as a module")
        return True
    except Exception as e:
        print(f"✗ IE501.py has syntax errors: {e}")
        return False

def check_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    if version < (3, 7):
        print("  Warning: Python 3.7+ recommended")
    return True

def main():
    print("=== IE501 Environment Check ===\n")
    
    check_python_version()
    print()
    
    results = [
        check_data(),
        check_ie501_module(),
    ]
    print()
    
    print("Optional for solver functionality:")
    check_mip()
    print()
    
    if all(results):
        print("✓ Core functionality is ready!")
        print("\nTest the greeting mode:")
        print("  python IE501.py --hi")
        print("\nRun the solver with demo dataset:")
        print("  python IE501.py --dataset demo")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())