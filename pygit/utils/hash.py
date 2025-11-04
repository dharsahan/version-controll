"""
Utility functions for SHA-1 hashing and object manipulation.
"""

import hashlib
import zlib
from typing import Tuple


def sha1_hash(data: bytes) -> str:
    """
    Calculate SHA-1 hash of data.
    
    Args:
        data: Raw bytes to hash
        
    Returns:
        40-character hexadecimal SHA-1 hash
    """
    return hashlib.sha1(data).hexdigest()


def hash_object_content(obj_type: str, content: bytes) -> Tuple[str, bytes]:
    """
    Create Git object format: [type] [size]\0[content]
    
    This is the fundamental format for all Git objects. The SHA-1 hash
    is computed on this full string, then the result is zlib-compressed
    for storage.
    
    Args:
        obj_type: Object type ('blob', 'tree', 'commit', 'tag')
        content: Raw object content
        
    Returns:
        Tuple of (SHA-1 hash, compressed data ready for storage)
    """
    # Create header: "type size\0"
    header = f"{obj_type} {len(content)}".encode('ascii')
    full_data = header + b'\x00' + content
    
    # Calculate hash
    sha = sha1_hash(full_data)
    
    # Compress for storage
    compressed = zlib.compress(full_data)
    
    return sha, compressed


def decompress_object(compressed_data: bytes) -> Tuple[str, bytes]:
    """
    Decompress and parse a Git object.
    
    Args:
        compressed_data: zlib-compressed object data
        
    Returns:
        Tuple of (object_type, content)
    """
    # Decompress
    full_data = zlib.decompress(compressed_data)
    
    # Find null byte separator
    null_idx = full_data.index(b'\x00')
    
    # Parse header
    header = full_data[:null_idx].decode('ascii')
    obj_type, size_str = header.split(' ', 1)
    
    # Extract content
    content = full_data[null_idx + 1:]
    
    # Verify size
    expected_size = int(size_str)
    if len(content) != expected_size:
        raise ValueError(f"Object size mismatch: expected {expected_size}, got {len(content)}")
    
    return obj_type, content


def object_path(repo_dir: str, sha: str) -> str:
    """
    Convert SHA-1 hash to object file path.
    
    Git stores objects as: .git/objects/XX/YYYY...
    where XX is the first 2 chars and YYYY is the remaining 38.
    
    Args:
        repo_dir: Repository root directory
        sha: 40-character SHA-1 hash
        
    Returns:
        Full path to object file
    """
    import os
    return os.path.join(repo_dir, '.git', 'objects', sha[:2], sha[2:])
