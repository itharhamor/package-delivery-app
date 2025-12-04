"""
Search package - exports all search algorithm classes.
"""
from .generic_search import GenericSearch
from .bfs import BreadthFirstSearch, SearchTreeNode as BFSSearchTreeNode
from .dfs import DepthFirstSearch, SearchTreeNode as DFSSearchTreeNode

__all__ = ['GenericSearch', 'BreadthFirstSearch', 'DepthFirstSearch', 'BFSSearchTreeNode', 'DFSSearchTreeNode']

