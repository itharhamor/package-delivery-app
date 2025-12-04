"""
Test grids for testing search algorithms.
"""
from models import GridData, Point, Tunnel


class TestGrids:
    """Pre-defined test grids for testing."""

    @staticmethod
    def get_simple_grid_1() -> GridData:
        """
        Test Grid 1: Simple 5x5 grid.
        - One store at (0,0)
        - One customer at (4,4)
        - No obstacles
        - Uniform traffic (all edges = 1)
        - Optimal path: 8 moves (right x4, up x4)
        - Expected cost: 8
        """
        grid = GridData(5, 5)

        # Store and customer
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))

        # Add uniform traffic (level 1) for all edges
        for y in range(5):
            for x in range(5):
                from_point = Point(x, y)

                # Right edge
                if x < 4:
                    to_point = Point(x + 1, y)
                    grid.traffic[(from_point, to_point)] = 1
                    grid.traffic[(to_point, from_point)] = 1

                # Up edge
                if y < 4:
                    to_point = Point(x, y + 1)
                    grid.traffic[(from_point, to_point)] = 1
                    grid.traffic[(to_point, from_point)] = 1

        return grid

    @staticmethod
    def get_simple_grid_2() -> GridData:
        """
        Test Grid 2: Simple 6x6 with obstacles.
        - One store at (0,0)
        - One customer at (5,5)
        - Blocked edges creating a barrier
        - Forces path to go around
        - Optimal path: 12 moves
        - Expected cost: 12-14 (depending on traffic)
        """
        grid = GridData(6, 6)

        # Store and customer
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(5, 5))

        # Add default traffic (level 1) for all edges
        for y in range(6):
            for x in range(6):
                from_point = Point(x, y)

                # Right edge
                if x < 5:
                    to_point = Point(x + 1, y)
                    grid.traffic[(from_point, to_point)] = 1
                    grid.traffic[(to_point, from_point)] = 1

                # Up edge
                if y < 5:
                    to_point = Point(x, y + 1)
                    grid.traffic[(from_point, to_point)] = 1
                    grid.traffic[(to_point, from_point)] = 1

        # Create a diagonal wall (blocked edges)
        TestGrids._block_edge(grid, 2, 1, 3, 1)  # Horizontal block
        TestGrids._block_edge(grid, 3, 1, 3, 2)  # Vertical block
        TestGrids._block_edge(grid, 3, 2, 4, 2)  # Horizontal block
        TestGrids._block_edge(grid, 4, 2, 4, 3)  # Vertical block
        TestGrids._block_edge(grid, 4, 3, 5, 3)  # Horizontal block

        return grid

    @staticmethod
    def get_complex_grid() -> GridData:
        """
        Test Grid 3: Complex 8x8 grid.
        - Two stores at (0,0) and (7,0)
        - Three customers at (3,3), (7,7), (0,7)
        - Multiple blocked edges
        - One tunnel connecting (1,1) to (6,6)
        - Variable traffic levels (1-4)
        - Tests all features: multiple stores, tunnels, varied traffic
        """
        grid = GridData(8, 8)

        # Stores
        grid.stores.append(Point(0, 0))
        grid.stores.append(Point(7, 0))

        # Customers
        grid.customers.append(Point(3, 3))
        grid.customers.append(Point(7, 7))
        grid.customers.append(Point(0, 7))

        # Tunnel
        grid.tunnels.append(Tunnel(Point(1, 1), Point(6, 6)))

        # Add traffic with varying levels
        for y in range(8):
            for x in range(8):
                from_point = Point(x, y)

                # Right edge
                if x < 7:
                    to_point = Point(x + 1, y)
                    traffic = TestGrids._get_traffic_level(x, y, x + 1, y)
                    grid.traffic[(from_point, to_point)] = traffic
                    grid.traffic[(to_point, from_point)] = traffic

                # Up edge
                if y < 7:
                    to_point = Point(x, y + 1)
                    traffic = TestGrids._get_traffic_level(x, y, x, y + 1)
                    grid.traffic[(from_point, to_point)] = traffic
                    grid.traffic[(to_point, from_point)] = traffic

        # Create blocked paths (maze-like structure)
        # Vertical wall
        TestGrids._block_edge(grid, 3, 0, 3, 1)
        TestGrids._block_edge(grid, 3, 1, 3, 2)
        TestGrids._block_edge(grid, 3, 2, 3, 3)

        # Horizontal barriers
        TestGrids._block_edge(grid, 4, 4, 5, 4)
        TestGrids._block_edge(grid, 5, 4, 6, 4)

        # More obstacles
        TestGrids._block_edge(grid, 2, 5, 2, 6)
        TestGrids._block_edge(grid, 5, 6, 5, 7)
        TestGrids._block_edge(grid, 1, 3, 2, 3)

        return grid

    @staticmethod
    def _get_traffic_level(x1: int, y1: int, x2: int, y2: int) -> int:
        """Get traffic level based on position (creates pattern)."""
        # Create interesting traffic patterns
        sum_coords = x1 + y1 + x2 + y2

        # Main roads (edges near borders) have low traffic
        if x1 == 0 or x2 == 0 or y1 == 0 or y2 == 0:
            return 1

        # Center has higher traffic
        if (3 <= x1 <= 4) and (3 <= y1 <= 4):
            return 4

        # Diagonal pattern
        if abs(x1 - y1) <= 1:
            return 3

        # Default medium traffic
        return 2

    @staticmethod
    def _block_edge(grid: GridData, x1: int, y1: int, x2: int, y2: int):
        """Block an edge between two points."""
        from_point = Point(x1, y1)
        to_point = Point(x2, y2)
        grid.traffic[(from_point, to_point)] = 0
        grid.traffic[(to_point, from_point)] = 0

    @staticmethod
    def get_all_test_grids() -> list:
        """Get all test grids."""
        return [
            TestGrids.get_simple_grid_1(),
            TestGrids.get_simple_grid_2(),
            TestGrids.get_complex_grid()
        ]

    @staticmethod
    def get_expected_solution(grid_index: int) -> str:
        """Get expected solution description for a test grid."""
        if grid_index == 1:
            return "Grid 1 Expected:\n- Optimal path length: 8 moves\n- Optimal cost: 8\n- Path: right, right, right, right, up, up, up, up"
        elif grid_index == 2:
            return "Grid 2 Expected:\n- Optimal path length: ~12 moves\n- Must navigate around diagonal wall\n- Multiple valid paths exist"
        elif grid_index == 3:
            return "Grid 3 Expected:\n- Multiple deliveries to optimize\n- Tunnel from (1,1) to (6,6) saves ~8 moves\n- Store at (0,0) best for customer at (3,3)\n- Store at (7,0) best for customer at (7,7)\n- Traffic levels vary: consider cost vs distance"
        else:
            return "Unknown grid"

