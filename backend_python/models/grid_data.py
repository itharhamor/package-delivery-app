"""
Grid Data model representing the delivery grid with stores, customers, tunnels, and traffic.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from .point import Point
from .tunnel import Tunnel


@dataclass
class GridData:
    """
    Represents the delivery grid with dimensions, locations, tunnels, and traffic.

    Attributes:
        m: Width of the grid
        n: Height of the grid
        stores: List of store locations
        customers: List of customer locations
        tunnels: List of tunnel connections
        traffic: Dictionary mapping edges to traffic levels (costs)
    """
    m: int  # Width
    n: int  # Height
    stores: List[Point] = field(default_factory=list)
    customers: List[Point] = field(default_factory=list)
    tunnels: List[Tunnel] = field(default_factory=list)
    traffic: Dict[Tuple[Point, Point], int] = field(default_factory=dict)

    def is_inside(self, p: Point) -> bool:
        """Check if point is within grid boundaries."""
        return 0 <= p.x < self.m and 0 <= p.y < self.n

    def get_traffic(self, from_point: Point, to_point: Point) -> int:
        """
        Get traffic level (cost) for an edge.
        Returns the traffic value if it exists, otherwise returns default value of 1.
        """
        edge = (from_point, to_point)

        # Try direct lookup
        if edge in self.traffic:
            return self.traffic[edge]

        # Return default traffic level
        return 1

    def is_valid_road(self, from_point: Point, to_point: Point) -> bool:
        """Check if there's a valid road (traffic > 0) between two points."""
        return self.get_traffic(from_point, to_point) > 0

    def get_tunnel_exit(self, p: Point) -> Point:
        """Get the exit point of a tunnel if the given point is a tunnel entrance."""
        for tunnel in self.tunnels:
            if tunnel.has_entrance(p):
                return tunnel.get_exit(p)
        return None

    def __str__(self):
        return f"GridData{{m={self.m}, n={self.n}, stores={len(self.stores)}, customers={len(self.customers)}, tunnels={len(self.tunnels)}, traffic_edges={len(self.traffic)}}}"

    def __repr__(self):
        return self.__str__()

