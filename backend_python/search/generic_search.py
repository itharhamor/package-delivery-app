"""
Generic Search framework - base class for all search algorithms.
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Set
from models.grid_data import GridData
from models.point import Point
from models.state import State
from models.node import Node


class GenericSearch(ABC):
    """
    Abstract base class for all search algorithms.
    Provides common functionality for search implementations.
    """

    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """
        Initialize the search with grid, start position, and target position.

        Args:
            grid_data: The delivery grid
            start: Starting position
            target: Target position
        """
        self.grid_data = grid_data
        self.start_position = start
        self.target_position = target
        self.nodes_expanded = 0

    @abstractmethod
    def search(self) -> Optional[Node]:
        """
        Execute the search algorithm.
        Must be implemented by subclasses.

        Returns:
            Node representing the goal state if found, None otherwise
        """
        pass

    def get_initial_state(self) -> State:
        """Get the initial state."""
        return State(self.start_position, self.target_position)

    def is_goal(self, state: State) -> bool:
        """Check if state is a goal state."""
        return state.is_goal()

    def get_actions(self, state: State) -> List[str]:
        """
        Get available actions from the current state.

        Args:
            state: Current state

        Returns:
            List of available actions (up, down, left, right, tunnel)
        """
        actions = []
        pos = state.position

        # Check basic movements
        if self._can_move(pos, Point(pos.x, pos.y + 1)):
            actions.append("up")
        if self._can_move(pos, Point(pos.x, pos.y - 1)):
            actions.append("down")
        if self._can_move(pos, Point(pos.x - 1, pos.y)):
            actions.append("left")
        if self._can_move(pos, Point(pos.x + 1, pos.y)):
            actions.append("right")

        # Check tunnel
        tunnel_exit = self.grid_data.get_tunnel_exit(pos)
        if tunnel_exit is not None:
            actions.append("tunnel")

        return actions

    def _can_move(self, from_point: Point, to_point: Point) -> bool:
        """
        Check if movement is possible between two points.

        Args:
            from_point: Starting point
            to_point: Destination point

        Returns:
            True if movement is valid, False otherwise
        """
        # Check bounds
        if not self.grid_data.is_inside(to_point):
            return False

        # Check if edge is blocked (traffic > 0 means valid)
        traffic = self.grid_data.get_traffic(from_point, to_point)
        return traffic > 0

    def get_result(self, state: State, action: str) -> State:
        """
        Apply an action to a state and return the resulting state.

        Args:
            state: Current state
            action: Action to apply

        Returns:
            New state after action

        Raises:
            ValueError: If action is invalid
        """
        current_pos = state.position
        action_lower = action.lower()

        if action_lower == "up":
            new_pos = Point(current_pos.x, current_pos.y + 1)
        elif action_lower == "down":
            new_pos = Point(current_pos.x, current_pos.y - 1)
        elif action_lower == "left":
            new_pos = Point(current_pos.x - 1, current_pos.y)
        elif action_lower == "right":
            new_pos = Point(current_pos.x + 1, current_pos.y)
        elif action_lower == "tunnel":
            new_pos = self.grid_data.get_tunnel_exit(current_pos)
            if new_pos is None:
                raise ValueError(f"No tunnel at position: {current_pos}")
        else:
            raise ValueError(f"Unknown action: {action}")

        return state.with_position(new_pos)

    def get_action_cost(self, state: State, action: str) -> int:
        """
        Get the cost of taking an action from a state.

        Args:
            state: Current state
            action: Action to take

        Returns:
            Cost of the action
        """
        from_point = state.position
        action_lower = action.lower()

        if action_lower == "tunnel":
            to_point = self.grid_data.get_tunnel_exit(from_point)
            if to_point is None:
                return 2**31 - 1  # Max int
            # Tunnel cost is Manhattan distance
            return abs(to_point.x - from_point.x) + abs(to_point.y - from_point.y)

        # Regular movement
        result_state = self.get_result(state, action)
        to_point = result_state.position

        return self.grid_data.get_traffic(from_point, to_point)

    def expand(self, node: Node) -> List[Node]:
        """
        Expand a node and return child nodes.

        Args:
            node: Node to expand

        Returns:
            List of child nodes
        """
        self.nodes_expanded += 1

        children = []
        state = node.state
        actions = self.get_actions(state)

        for action in actions:
            new_state = self.get_result(state, action)
            action_cost = self.get_action_cost(state, action)
            new_path_cost = node.path_cost + action_cost
            new_depth = node.depth + 1

            child = Node(
                state=new_state,
                parent=node,
                action=action,
                path_cost=new_path_cost,
                depth=new_depth
            )
            children.append(child)

        return children

    def get_nodes_expanded(self) -> int:
        """Get the number of nodes expanded during search."""
        return self.nodes_expanded

