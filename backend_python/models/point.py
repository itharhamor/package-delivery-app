"""
Point model representing a coordinate in the grid.
Immutable and hashable for use in sets and dictionaries.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    """Represents a point (x, y) on the grid."""
    x: int
    y: int

    def __str__(self):
        return f"Point{{x={self.x}, y={self.y}}}"

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def __hash__(self):
        return hash((self.x, self.y))

    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return self.x == other.x and self.y == other.y

