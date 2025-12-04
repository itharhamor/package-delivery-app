"""
Quick demonstration of multi-truck delivery system.
"""
from models import GridData, Point
from search.multi_bfs import find_multi_truck_path


def demo():
    """Run a simple demonstration."""
    print("="*70)
    print("Multi-Truck Delivery System Demonstration")
    print("="*70)
    
    # Create a 5x5 grid
    grid = GridData(5, 5)
    
    # Two stores (two trucks)
    grid.stores = [Point(0, 0), Point(4, 0)]
    print(f"\n📍 Stores (Trucks): {grid.stores}")
    
    # Three customers
    grid.customers = [Point(2, 2), Point(4, 4), Point(0, 4)]
    print(f"🏠 Customers: {grid.customers}")
    
    # Add uniform traffic (all edges cost 1)
    for y in range(5):
        for x in range(5):
            from_point = Point(x, y)
            
            if x < 4:
                to_point = Point(x + 1, y)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
            
            if y < 4:
                to_point = Point(x, y + 1)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
    
    print("\n🔍 Finding optimal multi-truck delivery plan...")
    result = find_multi_truck_path(grid, grid.stores, grid.customers)
    
    if result.success:
        print(f"\n✅ SUCCESS!")
        print(f"   Total Cost: {result.cost} moves")
        print(f"   Nodes Expanded: {result.nodes_expanded:,}")
        print(f"   Time: {result.time_ms:.1f}ms")
        
        print(f"\n📋 Delivery Plan ({len(result.actions)} actions):")
        for i, action in enumerate(result.actions, 1):
            print(f"   {i:2d}. {action}")
        
        print(f"\n🚚 Individual Truck Routes:")
        for truck_idx, path in result.truck_paths.items():
            print(f"   Truck {truck_idx}: {' → '.join(str(p) for p in path)}")
    else:
        print(f"\n❌ No solution found")
    
    print("\n" + "="*70)


if __name__ == '__main__':
    demo()
