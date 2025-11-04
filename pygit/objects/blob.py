"""
Blob object operations.

A blob is the simplest Git object type. It stores raw file content
with no metadata (no filename, no permissions, no directory info).
"""

from pygit.objects.base import write_object, read_object


def create_blob(repo_dir: str, content: bytes) -> str:
    """
    Create a blob object from raw content.
    
    This is equivalent to: git hash-object -w <file>
    
    Args:
        repo_dir: Repository root directory
        content: Raw file content
        
    Returns:
        SHA-1 hash of the blob
    """
    return write_object(repo_dir, 'blob', content)


def read_blob(repo_dir: str, sha: str) -> bytes:
    """
    Read a blob object's content.
    
    This is equivalent to: git cat-file blob <sha>
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash of the blob
        
    Returns:
        Raw blob content
        
    Raises:
        ValueError: If object is not a blob
    """
    obj_type, content = read_object(repo_dir, sha)
    
    if obj_type != 'blob':
        raise ValueError(f"Object {sha} is a {obj_type}, not a blob")
    
    return content


def create_blob_from_file(repo_dir: str, file_path: str) -> str:
    """
    Create a blob from a file in the working directory.
    
    Args:
        repo_dir: Repository root directory
        file_path: Path to file (relative or absolute)
        
    Returns:
        SHA-1 hash of the blob
    """
    with open(file_path, 'rb') as f:
        content = f.read()
    
    return create_blob(repo_dir, content)
