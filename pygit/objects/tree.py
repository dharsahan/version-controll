"""
Tree object operations.

A tree object represents a directory snapshot. It contains a list of entries,
where each entry points to a blob (file) or another tree (subdirectory).
"""

import struct
from typing import List, Tuple
from pygit.objects.base import write_object, read_object


class TreeEntry:
    """
    Represents a single entry in a tree object.
    
    Format: [mode] [path]\0[sha-1 binary]
    """
    
    def __init__(self, mode: str, path: str, sha: str):
        """
        Args:
            mode: File mode (e.g., '100644', '100755', '040000')
            path: Filename or directory name
            sha: SHA-1 hash (40 chars hex)
        """
        self.mode = mode
        self.path = path
        self.sha = sha
    
    def __repr__(self):
        return f"TreeEntry(mode={self.mode}, path={self.path}, sha={self.sha[:7]}...)"
    
    def to_bytes(self) -> bytes:
        """
        Convert entry to binary format for storage.
        
        Returns:
            Binary representation: [mode] [path]\0[20-byte binary SHA-1]
        """
        # Mode and path as ASCII
        entry = f"{self.mode} {self.path}".encode('ascii')
        # Null separator
        entry += b'\x00'
        # SHA-1 as raw binary (20 bytes)
        entry += bytes.fromhex(self.sha)
        
        return entry
    
    @staticmethod
    def from_bytes(data: bytes, offset: int) -> Tuple['TreeEntry', int]:
        """
        Parse a tree entry from binary data.
        
        Args:
            data: Binary tree object content
            offset: Starting position in data
            
        Returns:
            Tuple of (TreeEntry, next_offset)
        """
        # Find null byte separator
        null_idx = data.index(b'\x00', offset)
        
        # Parse mode and path
        header = data[offset:null_idx].decode('ascii')
        mode, path = header.split(' ', 1)
        
        # Extract 20-byte binary SHA-1
        sha_bytes = data[null_idx + 1:null_idx + 21]
        sha = sha_bytes.hex()
        
        entry = TreeEntry(mode, path, sha)
        next_offset = null_idx + 21
        
        return entry, next_offset


def create_tree(repo_dir: str, entries: List[TreeEntry]) -> str:
    """
    Create a tree object from a list of entries.
    
    This is equivalent to: git write-tree
    
    Args:
        repo_dir: Repository root directory
        entries: List of TreeEntry objects (must be sorted by path)
        
    Returns:
        SHA-1 hash of the tree
    """
    # Sort entries by path (Git requirement)
    sorted_entries = sorted(entries, key=lambda e: e.path)
    
    # Build binary content
    content = b''.join(entry.to_bytes() for entry in sorted_entries)
    
    return write_object(repo_dir, 'tree', content)


def read_tree(repo_dir: str, sha: str) -> List[TreeEntry]:
    """
    Read a tree object and parse its entries.
    
    This is equivalent to: git ls-tree <sha>
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash of the tree
        
    Returns:
        List of TreeEntry objects
        
    Raises:
        ValueError: If object is not a tree
    """
    obj_type, content = read_object(repo_dir, sha)
    
    if obj_type != 'tree':
        raise ValueError(f"Object {sha} is a {obj_type}, not a tree")
    
    # Parse all entries
    entries = []
    offset = 0
    
    while offset < len(content):
        entry, offset = TreeEntry.from_bytes(content, offset)
        entries.append(entry)
    
    return entries


def parse_tree_recursive(repo_dir: str, tree_sha: str, prefix: str = '') -> List[Tuple[str, str, str]]:
    """
    Recursively parse a tree and all its subtrees.
    
    Args:
        repo_dir: Repository root directory
        tree_sha: SHA-1 hash of the tree
        prefix: Path prefix for nested trees
        
    Returns:
        List of (full_path, mode, sha) tuples for all files
    """
    entries = read_tree(repo_dir, tree_sha)
    result = []
    
    for entry in entries:
        full_path = f"{prefix}{entry.path}" if prefix else entry.path
        
        if entry.mode == '040000':  # It's a subdirectory
            # Recursively parse subtree
            result.extend(parse_tree_recursive(repo_dir, entry.sha, full_path + '/'))
        else:
            # It's a file
            result.append((full_path, entry.mode, entry.sha))
    
    return result
