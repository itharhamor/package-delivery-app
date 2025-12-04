"""
State model representing a state in the search space.
Immutable for safe usage in search algorithms.
"""
from dataclasses import dataclass
from typing import Tuple
from .point import Point


@dataclass(frozen=True)
class State:
    """
    Represents a state in the search space.
    Contains position, target, and delivery status.
    Immutable to ensure safe usage in search algorithms.
    """
    position: Point
    target: Point
    delivered: bool = False

    def is_goal(self) -> bool:
        """Check if this is a goal state."""
        return self.position == self.target

    def with_position(self, new_position: Point) -> 'State':
        """Create a new state with updated position."""
        return State(new_position, self.target, self.delivered)

    def with_delivery(self) -> 'State':
        """Create a new state with delivery completed."""
        return State(self.position, self.target, True)

    def __str__(self):
        return f"State[pos={self.position}, target={self.target}, delivered={self.delivered}]"

    def __repr__(self):
        return self.__str__()

    def __hash__(self):
        return hash((self.position, self.target, self.delivered))

    def __eq__(self, other):
        if not isinstance(other, State):
            return False
        return (self.position == other.position and
                self.target == other.target and
                self.delivered == other.delivered)

