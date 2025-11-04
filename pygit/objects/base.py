"""
Base operations for Git objects.

This module provides the fundamental operations for reading and writing
objects to the Git object database.
"""

import os
from typing import Tuple
from pygit.utils.hash import hash_object_content, decompress_object, object_path


def write_object(repo_dir: str, obj_type: str, content: bytes) -> str:
    """
    Write an object to the Git object database.
    
    This is the fundamental "hash-object -w" operation. It:
    1. Creates the header + content format
    2. Calculates SHA-1 hash
    3. Compresses with zlib
    4. Writes to .git/objects/XX/YYYY...
    
    Args:
        repo_dir: Repository root directory
        obj_type: Object type ('blob', 'tree', 'commit', 'tag')
        content: Raw object content
        
    Returns:
        SHA-1 hash of the object
    """
    # Create object format and get hash
    sha, compressed = hash_object_content(obj_type, content)
    
    # Construct file path
    obj_file = object_path(repo_dir, sha)
    
    # Create directory if needed
    obj_dir = os.path.dirname(obj_file)
    os.makedirs(obj_dir, exist_ok=True)
    
    # Write compressed data (if not already exists)
    if not os.path.exists(obj_file):
        with open(obj_file, 'wb') as f:
            f.write(compressed)
    
    return sha


def read_object(repo_dir: str, sha: str) -> Tuple[str, bytes]:
    """
    Read an object from the Git object database.
    
    This is the fundamental "cat-file" operation. It:
    1. Locates the object file at .git/objects/XX/YYYY...
    2. Reads and decompresses with zlib
    3. Parses the header to get type and size
    4. Returns the content
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash (can be abbreviated)
        
    Returns:
        Tuple of (object_type, content)
        
    Raises:
        FileNotFoundError: If object doesn't exist
    """
    # Handle abbreviated hashes
    if len(sha) < 40:
        sha = resolve_abbreviated_hash(repo_dir, sha)
    
    # Get object path
    obj_file = object_path(repo_dir, sha)
    
    # Read compressed data
    if not os.path.exists(obj_file):
        raise FileNotFoundError(f"Object {sha} not found")
    
    with open(obj_file, 'rb') as f:
        compressed = f.read()
    
    # Decompress and parse
    return decompress_object(compressed)


def resolve_abbreviated_hash(repo_dir: str, short_sha: str) -> str:
    """
    Resolve an abbreviated SHA-1 hash to its full form.
    
    Args:
        repo_dir: Repository root directory
        short_sha: Abbreviated hash (minimum 4 characters)
        
    Returns:
        Full 40-character SHA-1 hash
        
    Raises:
        ValueError: If hash is ambiguous or not found
    """
    if len(short_sha) < 4:
        raise ValueError("Hash must be at least 4 characters")
    
    # Search in the appropriate subdirectory
    subdir = os.path.join(repo_dir, '.git', 'objects', short_sha[:2])
    
    if not os.path.exists(subdir):
        raise FileNotFoundError(f"No objects found matching {short_sha}")
    
    # Find matching files
    prefix = short_sha[2:]
    matches = []
    
    for filename in os.listdir(subdir):
        if filename.startswith(prefix):
            matches.append(short_sha[:2] + filename)
    
    if len(matches) == 0:
        raise FileNotFoundError(f"No objects found matching {short_sha}")
    elif len(matches) > 1:
        raise ValueError(f"Ambiguous hash {short_sha}: matches {matches}")
    
    return matches[0]


def object_exists(repo_dir: str, sha: str) -> bool:
    """
    Check if an object exists in the database.
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash
        
    Returns:
        True if object exists, False otherwise
    """
    obj_file = object_path(repo_dir, sha)
    return os.path.exists(obj_file)
