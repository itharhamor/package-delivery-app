"""
Tunnel model representing a tunnel connection between two points on the grid.
Tunnels allow instant travel between two distant points.
"""
from .point import Point


class Tunnel:
    """Represents a tunnel connecting two points on the grid."""
    
    def __init__(self, a: Point, b: Point):
        """Initialize tunnel."""
        if a is None or b is None:
            raise ValueError("Tunnel points cannot be None")
        if a == b:
            raise ValueError("Tunnel cannot connect a point to itself")
        self.a = a
        self.b = b

    def get_cost(self) -> int:
        """Calculate tunnel cost as Manhattan distance."""
        return abs(self.a.x - self.b.x) + abs(self.a.y - self.b.y)

    def has_entrance(self, p: Point) -> bool:
        """Check if point is an entrance to this tunnel."""
        return p == self.a or p == self.b

    def get_exit(self, entrance: Point) -> Point:
        """Get the exit point for a given entrance."""
        if entrance == self.a:
            return self.b
        if entrance == self.b:
            return self.a
        return None

    def connects(self, p1: Point, p2: Point) -> bool:
        """Check if tunnel connects two points."""
        return (p1 == self.a and p2 == self.b) or (p1 == self.b and p2 == self.a)

    def __str__(self):
        return f"Tunnel[({self.a.x},{self.a.y}) <-> ({self.b.x},{self.b.y}), cost={self.get_cost()}]"

    def __repr__(self):
        return f"Tunnel({self.a!r}, {self.b!r})"

