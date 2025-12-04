"""
Node model representing a node in the search tree.
"""
from dataclasses import dataclass
from typing import List, Optional
from .state import State


@dataclass
class Node:
    """
    Represents a node in the search tree.

    Attributes:
        state: The state at this node
        parent: The parent node (None for root)
        action: The action taken to reach this node
        path_cost: Total cost from root to this node
        depth: Depth in the search tree
    """
    state: State
    parent: Optional['Node'] = None
    action: Optional[str] = None
    path_cost: int = 0
    depth: int = 0

    def is_root(self) -> bool:
        """Check if this is the root node."""
        return self.parent is None

    def get_path_actions(self) -> List[str]:
        """Get list of actions from root to this node."""
        path = []
        current = self

        while current.parent is not None:
            path.insert(0, current.action)
            current = current.parent

        return path

    def __str__(self):
        return f"Node[state={self.state}, action={self.action}, cost={self.path_cost}, depth={self.depth}]"

    def __repr__(self):
        return self.__str__()

