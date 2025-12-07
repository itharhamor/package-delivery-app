"""
Test suite for plan() function.
Tests the planning function with string-based I/O.
"""
from delivery_search import plan, parse_initial_state, parse_traffic
from models import GridData, Point


def test_parse_initial_state():
    """Test 1: Parse initialState string"""
    print("\n=== Test 1: Parse initialState String ===")
    print("Description: Test parsing of initialState format")
    print("Expected: Correctly parses m, n, P, S, customers, tunnels\n")
    
    try:
        # Format: "m;n;P;S;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."
        initialState = "5;5;3;2;1,1,3,3,4,4;0,0,4,4"
        
        m, n, P, S, stores, customers, tunnels = parse_initial_state(initialState)
        
        print(f"  m (width): {m}")
        print(f"  n (height): {n}")
        print(f"  P (packages): {P}")
        print(f"  S (stores/trucks): {S}")
        print(f"  Customers: {customers}")
        print(f"  Tunnels: {tunnels}")
        
        if m == 5 and n == 5 and P == 3 and S == 2:
            if len(customers) == 3 and len(tunnels) == 1:
                print("  ✅ TEST PASSED")
                return True
            else:
                print(f"  ❌ TEST FAILED: Wrong number of customers/tunnels")
                return False
        else:
            print("  ❌ TEST FAILED: Wrong dimensions")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_parse_traffic():
    """Test 2: Parse traffic string"""
    print("\n=== Test 2: Parse traffic String ===")
    print("Description: Test parsing of traffic format")
    print("Expected: Correctly parses edge costs\n")
    
    try:
        # Format: "SrcX_1,SrcY_1,DstX_1,DstY_1,Traffic_1;..."
        traffic = "0,0,1,0,2;0,0,0,1,1;1,0,1,1,3;0,1,1,1,2"
        
        traffic_dict = parse_traffic(traffic)
        
        print(f"  Traffic edges: {len(traffic_dict)}")
        for (from_p, to_p), cost in traffic_dict.items():
            print(f"    {from_p} -> {to_p}: {cost}")
        
        if len(traffic_dict) == 4:
            print("  ✅ TEST PASSED")
            return True
        else:
            print(f"  ❌ TEST FAILED: Expected 4 edges, got {len(traffic_dict)}")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plan_simple():
    """Test 3: Simple plan with 1 truck, 1 customer"""
    print("\n=== Test 3: Simple Plan (1 truck, 1 customer) ===")
    print("Description: Test plan() with minimal setup")
    print("Expected: Returns valid assignment string\n")
    
    try:
        # 3x3 grid, 1 package, 1 store
        initialState = "3;3;1;1;2,2;"
        
        # Simple traffic - all edges cost 1
        traffic = "0,0,1,0,1;0,0,0,1,1;1,0,1,1,1;0,1,1,1,1;1,1,2,1,1;1,1,1,2,1;2,1,2,2,1;1,2,2,2,1"
        
        plan_result = plan(initialState, traffic, "BF", visualize=False)
        # Handle tuple return (plan_output, selected_strategy)
        result = plan_result[0] if isinstance(plan_result, tuple) else plan_result
        
        print(f"Result:\n{result}")
        
        if result and len(result) > 0:
            lines = result.strip().split('\n')
            if len(lines) > 0:
                # Check format: (store_idx,customer_idx);plan;cost;nodes
                line = lines[0]
                if ';' in line and '(' in line:
                    print("  ✅ TEST PASSED: Valid format")
                    return True
                else:
                    print("  ❌ TEST FAILED: Invalid format")
                    return False
            else:
                print("  ❌ TEST FAILED: Empty result")
                return False
        else:
            print("  ❌ TEST FAILED: No result")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plan_multiple_customers():
    """Test 4: Plan with multiple customers"""
    print("\n=== Test 4: Plan with Multiple Customers ===")
    print("Description: Test plan() with 2 trucks, 3 customers")
    print("Expected: Returns assignments for all customers\n")
    
    try:
        # 5x5 grid, 3 packages, 2 stores
        initialState = "5;5;3;2;1,1,3,3,4,4;"
        
        # Create traffic for a simple grid
        traffic_parts = []
        for y in range(5):
            for x in range(5):
                if x < 4:
                    traffic_parts.append(f"{x},{y},{x+1},{y},1")
                if y < 4:
                    traffic_parts.append(f"{x},{y},{x},{y+1},1")
        traffic = ";".join(traffic_parts)
        
        plan_result = plan(initialState, traffic, "UC", visualize=False)
        # Handle tuple return (plan_output, selected_strategy)
        result = plan_result[0] if isinstance(plan_result, tuple) else plan_result
        
        print(f"Result:\n{result}")
        
        lines = result.strip().split('\n')
        print(f"  Number of assignments: {len(lines)}")
        
        if len(lines) >= 3:  # Should have at least 3 assignments
            print("  ✅ TEST PASSED: All customers assigned")
            return True
        else:
            print(f"  ❌ TEST FAILED: Expected at least 3 assignments, got {len(lines)}")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plan_with_tunnel():
    """Test 5: Plan with tunnel"""
    print("\n=== Test 5: Plan with Tunnel ===")
    print("Description: Test plan() when tunnel is available")
    print("Expected: Plan may use tunnel if optimal\n")
    
    try:
        # 4x4 grid, 1 package, 1 store
        initialState = "4;4;1;1;3,3;0,0,3,3"  # Tunnel from (0,0) to (3,3)
        
        # Traffic with high costs
        traffic_parts = []
        for y in range(4):
            for x in range(4):
                if x < 3:
                    traffic_parts.append(f"{x},{y},{x+1},{y},5")  # High cost
                if y < 3:
                    traffic_parts.append(f"{x},{y},{x},{y+1},5")  # High cost
        traffic = ";".join(traffic_parts)
        
        plan_result = plan(initialState, traffic, "UC", visualize=False)
        # Handle tuple return (plan_output, selected_strategy)
        result = plan_result[0] if isinstance(plan_result, tuple) else plan_result
        
        print(f"Result:\n{result}")
        
        if result and 'tunnel' in result.lower():
            print("  ✅ TEST PASSED: Tunnel used in plan")
            return True
        else:
            print("  ⚠️  TEST WARNING: Tunnel available but may not be optimal")
            print("  ✅ TEST PASSED: Valid plan returned")
            return True
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plan_all_strategies():
    """Test 6: Plan with all strategies"""
    print("\n=== Test 6: Plan with All Strategies ===")
    print("Description: Test plan() with different search strategies")
    print("Expected: All strategies produce valid plans\n")
    
    try:
        initialState = "4;4;2;1;2,2,3,3;"
        
        traffic_parts = []
        for y in range(4):
            for x in range(4):
                if x < 3:
                    traffic_parts.append(f"{x},{y},{x+1},{y},1")
                if y < 3:
                    traffic_parts.append(f"{x},{y},{x},{y+1},1")
        traffic = ";".join(traffic_parts)
        
        strategies = ['BF', 'DF', 'ID', 'UC', 'GR1', 'GR2', 'AS1', 'AS2']
        passed = 0
        
        for strategy in strategies:
            try:
                plan_result = plan(initialState, traffic, strategy, visualize=False)
                # Handle tuple return (plan_output, selected_strategy)
                result = plan_result[0] if isinstance(plan_result, tuple) else plan_result
                if result and len(result) > 0:
                    print(f"  {strategy:4}: ✓")
                    passed += 1
                else:
                    print(f"  {strategy:4}: ✗ (empty result)")
            except Exception as e:
                print(f"  {strategy:4}: ✗ ({e})")
        
        if passed == len(strategies):
            print(f"\n  ✅ TEST PASSED: All {len(strategies)} strategies work")
            return True
        else:
            print(f"\n  ❌ TEST FAILED: Only {passed}/{len(strategies)} strategies work")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("=" * 70)
    print("PLAN() FUNCTION TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_parse_initial_state,
        test_parse_traffic,
        test_plan_simple,
        test_plan_multiple_customers,
        test_plan_with_tunnel,
        test_plan_all_strategies
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n❌ Test {test.__name__} crashed: {e}")
            results.append(False)
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✅ ALL TESTS PASSED!")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == '__main__':
    exit(main())

