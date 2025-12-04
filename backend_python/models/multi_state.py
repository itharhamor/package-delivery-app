"""
Multi-truck delivery state representation.
Supports multiple trucks, each starting at their home store.
Each truck can pick up packages and deliver to customers independently.
"""
from typing import FrozenSet, Tuple, Optional
from .point import Point


class MultiState:
    """
    State for multi-truck delivery problem.
    
    Design Decision: One truck moves per state transition (sequential model).
    This keeps the branching factor manageable and makes it easier to track
    individual truck costs.
    
    State Components:
    - truck_positions: Tuple of (store_index, current_position) for each truck
    - truck_packages: Tuple of optional customer destinations each truck carries
    - delivered: Frozenset of customer indices that have been delivered to
    
    Immutable and hashable for efficient duplicate detection.
    """
    
    def __init__(self, 
                 truck_positions: Tuple[Tuple[int, Point], ...],
                 truck_packages: Tuple[Optional[int], ...],
                 delivered: FrozenSet[int]):
        """
        Initialize multi-truck state.
        
        Args:
            truck_positions: Tuple of (home_store_index, current_position) for each truck
            truck_packages: Tuple of customer indices each truck carries (None if empty)
            delivered: Frozenset of customer indices already delivered to
        """
        self.truck_positions = truck_positions
        self.truck_packages = truck_packages
        self.delivered = delivered
        
        # Cache hash for performance
        self._hash = None
    
    @staticmethod
    def create_initial(stores: list) -> 'MultiState':
        """
        Create initial state with all trucks at their home stores.
        
        Args:
            stores: List of store Point locations
            
        Returns:
            Initial MultiState with trucks at stores, no packages, no deliveries
        """
        truck_positions = tuple((i, stores[i]) for i in range(len(stores)))
        truck_packages = tuple(None for _ in stores)
        delivered = frozenset()
        
        return MultiState(truck_positions, truck_packages, delivered)
    
    def is_goal(self, num_customers: int) -> bool:
        """
        Check if all customers have been delivered to.
        
        Args:
            num_customers: Total number of customers
            
        Returns:
            True if all customers delivered
        """
        return len(self.delivered) == num_customers
    
    def get_truck_position(self, truck_index: int) -> Point:
        """Get current position of specified truck."""
        return self.truck_positions[truck_index][1]
    
    def get_truck_home(self, truck_index: int) -> int:
        """Get home store index of specified truck."""
        return self.truck_positions[truck_index][0]
    
    def get_truck_package(self, truck_index: int) -> Optional[int]:
        """Get customer index that truck is carrying (None if empty)."""
        return self.truck_packages[truck_index]
    
    def is_truck_at_home(self, truck_index: int, stores: list) -> bool:
        """Check if truck is at its home store."""
        home_store_idx = self.get_truck_home(truck_index)
        current_pos = self.get_truck_position(truck_index)
        return current_pos == stores[home_store_idx]
    
    def move_truck(self, truck_index: int, new_position: Point) -> 'MultiState':
        """
        Create new state with truck moved to new position.
        
        Args:
            truck_index: Index of truck to move
            new_position: New position for the truck
            
        Returns:
            New MultiState with updated truck position
        """
        new_positions = list(self.truck_positions)
        home_store, _ = new_positions[truck_index]
        new_positions[truck_index] = (home_store, new_position)
        
        return MultiState(
            tuple(new_positions),
            self.truck_packages,
            self.delivered
        )
    
    def pickup_package(self, truck_index: int, customer_index: int) -> 'MultiState':
        """
        Create new state with truck picking up package for customer.
        
        Args:
            truck_index: Index of truck picking up package
            customer_index: Index of customer to deliver to
            
        Returns:
            New MultiState with truck carrying package
        """
        new_packages = list(self.truck_packages)
        new_packages[truck_index] = customer_index
        
        return MultiState(
            self.truck_positions,
            tuple(new_packages),
            self.delivered
        )
    
    def deliver_and_return(self, truck_index: int, stores: list) -> 'MultiState':
        """
        Create new state with truck delivering package and returning home.
        
        This is a combined action: deliver + instant return to home store (zero cost).
        
        Args:
            truck_index: Index of truck delivering
            stores: List of store locations
            
        Returns:
            New MultiState with delivery complete and truck back at home
        """
        customer_index = self.truck_packages[truck_index]
        if customer_index is None:
            raise ValueError(f"Truck {truck_index} has no package to deliver")
        
        # Update delivered set
        new_delivered = self.delivered | {customer_index}
        
        # Clear truck's package
        new_packages = list(self.truck_packages)
        new_packages[truck_index] = None
        
        # Return truck to home store
        home_store_idx = self.get_truck_home(truck_index)
        home_position = stores[home_store_idx]
        new_positions = list(self.truck_positions)
        new_positions[truck_index] = (home_store_idx, home_position)
        
        return MultiState(
            tuple(new_positions),
            tuple(new_packages),
            frozenset(new_delivered)
        )
    
    def __hash__(self) -> int:
        """Hash for use in sets and dicts."""
        if self._hash is None:
            self._hash = hash((
                self.truck_positions,
                self.truck_packages,
                self.delivered
            ))
        return self._hash
    
    def __eq__(self, other) -> bool:
        """Equality comparison."""
        if not isinstance(other, MultiState):
            return False
        return (
            self.truck_positions == other.truck_positions and
            self.truck_packages == other.truck_packages and
            self.delivered == other.delivered
        )
    
    def __str__(self) -> str:
        """String representation for debugging."""
        trucks_info = []
        for i, ((home, pos), pkg) in enumerate(zip(self.truck_positions, self.truck_packages)):
            pkg_str = f"→C{pkg}" if pkg is not None else "empty"
            trucks_info.append(f"T{i}@{pos}({pkg_str})")
        
        return f"MultiState[{', '.join(trucks_info)}, delivered={set(self.delivered)}]"
    
    def __repr__(self) -> str:
        return self.__str__()
