"""
Installation verification and setup assistant.
Checks all Python backend dependencies and configuration.
"""

import sys
import os
import subprocess
from pathlib import Path


def print_header(text):
    """Print a formatted header."""
    print("\n" + "╔" + "═" * 38 + "╗")
    print("║  " + text.ljust(36) + "║")
    print("╚" + "═" * 38 + "╝")


def print_section(text):
    """Print a section header."""
    print(f"\n📋 {text}")
    print("─" * 40)


def check_python_version():
    """Check if Python version is 3.7 or higher."""
    print_section("Python Version")
    version = sys.version_info
    version_str = f"Python {version.major}.{version.minor}.{version.micro}"
    print(f"Current: {version_str}")

    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7 or higher is required")
        return False

    print("✅ Python version is compatible")
    return True


def check_imports():
    """Check if all required modules can be imported."""
    print_section("Module Imports")

    required_modules = [
        'dataclasses',
        'abc',
        'json',
        'collections',
        'pathlib'
    ]

    all_ok = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - NOT FOUND")
            all_ok = False

    return all_ok


def check_project_structure():
    """Check if project directory structure is complete."""
    print_section("Project Structure")

    backend_dir = Path(".")

    required_dirs = [
        "models",
        "search",
        "util"
    ]

    required_files = [
        "models/__init__.py",
        "models/point.py",
        "models/grid_data.py",
        "models/state.py",
        "models/node.py",
        "models/tunnel.py",
        "search/__init__.py",
        "search/generic_search.py",
        "search/bfs.py",
        "search/dfs.py",
        "util/__init__.py",
        "util/test_grids.py",
        "app.py",
        "delivery_search.py",
        "test_bfs.py",
        "test_dfs.py"
    ]

    all_ok = True

    print("\nDirectories:")
    for dir_name in required_dirs:
        dir_path = backend_dir / dir_name
        if dir_path.exists() and dir_path.is_dir():
            print(f"  ✅ {dir_name}/")
        else:
            print(f"  ❌ {dir_name}/ - NOT FOUND")
            all_ok = False

    print("\nFiles:")
    for file_name in required_files:
        file_path = backend_dir / file_name
        if file_path.exists() and file_path.is_file():
            size_kb = file_path.stat().st_size / 1024
            print(f"  ✅ {file_name:30} ({size_kb:.1f} KB)")
        else:
            print(f"  ❌ {file_name:30} - NOT FOUND")
            all_ok = False

    return all_ok


def check_flask_installation():
    """Check if Flask is installed."""
    print_section("Flask Installation")

    try:
        import flask
        version = flask.__version__
        print(f"✅ Flask {version} is installed")
        return True
    except ImportError:
        print("❌ Flask is NOT installed")
        print("\nTo install Flask, run:")
        print("  pip install -r requirements.txt")
        print("\nOr manually:")
        print("  pip install Flask==2.3.0 Flask-CORS==4.0.0")
        return False


def check_data_model_integrity():
    """Check if data models can be instantiated."""
    print_section("Data Model Integrity")

    try:
        from models import Point, GridData, State, Node, Tunnel

        # Test Point
        p1 = Point(0, 0)
        p2 = Point(3, 3)
        print(f"✅ Point: {p1} and {p2}")

        # Test GridData
        grid = GridData(5, 5)
        grid.stores.append(p1)
        grid.customers.append(p2)
        print(f"✅ GridData: {grid}")

        # Test State
        state = State(p1, p2)
        print(f"✅ State: {state}")

        # Test Node
        node = Node(state)
        print(f"✅ Node: {node}")

        # Test Tunnel
        tunnel = Tunnel(p1, p2)
        print(f"✅ Tunnel: {tunnel}")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_search_algorithms():
    """Check if search algorithms can be instantiated."""
    print_section("Search Algorithms")

    try:
        from models import GridData, Point
        from search import BreadthFirstSearch, DepthFirstSearch
        from util.test_grids import TestGrids

        # Get test grid
        grid = TestGrids.get_simple_grid_1()
        store = grid.stores[0]
        customer = grid.customers[0]

        # Test BFS instantiation
        bfs = BreadthFirstSearch(grid, store, customer)
        print(f"✅ BreadthFirstSearch instantiated")

        # Test DFS instantiation
        dfs = DepthFirstSearch(grid, store, customer)
        print(f"✅ DepthFirstSearch instantiated")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_simple_search():
    """Run a simple search to verify everything works."""
    print_section("Simple Search Test")

    try:
        from models import GridData, Point
        from search import BreadthFirstSearch

        # Create minimal grid
        grid = GridData(3, 3)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(2, 2))

        # Add traffic
        for y in range(3):
            for x in range(3):
                from_p = Point(x, y)
                if x < 2:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 2:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1

        # Run search
        bfs = BreadthFirstSearch(grid, Point(0, 0), Point(2, 2))
        result = bfs.search()

        if result:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes = bfs.get_nodes_expanded()
            print(f"✅ Search completed successfully!")
            print(f"   Path: {path}")
            print(f"   Cost: {cost}")
            print(f"   Nodes: {nodes}")
            return True
        else:
            print("❌ Search failed to find path")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verification checks."""
    print_header("Backend Setup Verification")

    print(f"Current directory: {os.getcwd()}")
    print(f"Python executable: {sys.executable}")

    results = {
        "Python Version": check_python_version(),
        "Built-in Imports": check_imports(),
        "Project Structure": check_project_structure(),
        "Flask Installation": check_flask_installation(),
        "Data Models": check_data_model_integrity(),
        "Search Algorithms": check_search_algorithms(),
        "Simple Search Test": run_simple_search(),
    }

    print_header("Verification Summary")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"{status} {test_name}")

    print(f"\nTotal: {passed}/{total} checks passed")

    if passed == total:
        print("\n🎉 All checks passed! Backend is ready to use.")
        print("\nTo start the server, run:")
        print("  python app.py")
        print("\nThe server will be available at:")
        print("  http://localhost:5000")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  1. Make sure you're in the backend_python directory")
        print("  2. Install Flask: pip install -r requirements.txt")
        print("  3. Verify Python 3.7+ is installed")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

