"""
Comprehensive test runner for all new functionality.
Runs tests for path(), plan(), and new search algorithms.
"""
import sys
import subprocess


def run_test_file(test_file):
    """Run a test file and return success status"""
    print(f"\n{'='*70}")
    print(f"Running {test_file}")
    print('='*70)
    
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=False,
            text=True
        )
        return result.returncode == 0
    except Exception as e:
        print(f"Error running {test_file}: {e}")
        return False


def main():
    """Run all new test suites"""
    print("="*70)
    print("COMPREHENSIVE TEST SUITE - NEW FUNCTIONALITY")
    print("="*70)
    
    test_files = [
        'test_path_function.py',
        'test_plan_function.py',
        'test_greedy_astar.py'
    ]
    
    results = {}
    for test_file in test_files:
        success = run_test_file(test_file)
        results[test_file] = success
    
    print("\n" + "="*70)
    print("OVERALL TEST SUMMARY")
    print("="*70)
    
    for test_file, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_file:30} {status}")
    
    total_passed = sum(1 for s in results.values() if s)
    total = len(results)
    
    print(f"\nTotal: {total_passed}/{total} test suites passed")
    
    if total_passed == total:
        print("\n✅ ALL TEST SUITES PASSED!")
        return 0
    else:
        print("\n❌ SOME TEST SUITES FAILED")
        return 1


if __name__ == '__main__':
    exit(main())

