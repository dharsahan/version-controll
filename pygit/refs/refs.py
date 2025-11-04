"""
Reference management (branches, tags, HEAD).

References are mutable pointers to commits. They're stored as simple
text files in .git/refs/ and allow humans to work with names instead of hashes.
"""

import os
from typing import Optional


def read_ref(repo_dir: str, ref: str) -> Optional[str]:
    """
    Read a reference and resolve it to a SHA-1 hash.
    
    Args:
        repo_dir: Repository root directory
        ref: Reference name (e.g., 'refs/heads/master', 'HEAD')
        
    Returns:
        SHA-1 hash or None if ref doesn't exist
    """
    ref_path = os.path.join(repo_dir, '.git', ref)
    
    if not os.path.exists(ref_path):
        return None
    
    with open(ref_path, 'r') as f:
        content = f.read().strip()
    
    # Check if it's a symbolic reference
    if content.startswith('ref: '):
        # Recursively resolve
        target = content[5:]
        return read_ref(repo_dir, target)
    
    # Direct hash reference
    return content


def write_ref(repo_dir: str, ref: str, sha: str):
    """
    Write a reference (branch or tag).
    
    Args:
        repo_dir: Repository root directory
        ref: Reference name (e.g., 'refs/heads/master')
        sha: SHA-1 hash to point to
    """
    ref_path = os.path.join(repo_dir, '.git', ref)
    
    # Create directory if needed
    os.makedirs(os.path.dirname(ref_path), exist_ok=True)
    
    with open(ref_path, 'w') as f:
        f.write(sha + '\n')


def create_symbolic_ref(repo_dir: str, ref: str, target: str):
    """
    Create a symbolic reference.
    
    Args:
        repo_dir: Repository root directory
        ref: Reference name (e.g., 'HEAD')
        target: Target reference (e.g., 'refs/heads/master')
    """
    ref_path = os.path.join(repo_dir, '.git', ref)
    
    os.makedirs(os.path.dirname(ref_path), exist_ok=True)
    
    with open(ref_path, 'w') as f:
        f.write(f'ref: {target}\n')


def read_head(repo_dir: str) -> Optional[str]:
    """
    Read HEAD and resolve to SHA-1.
    
    Args:
        repo_dir: Repository root directory
        
    Returns:
        SHA-1 hash or None
    """
    return read_ref(repo_dir, 'HEAD')


def get_head_branch(repo_dir: str) -> Optional[str]:
    """
    Get the current branch name (if HEAD is not detached).
    
    Args:
        repo_dir: Repository root directory
        
    Returns:
        Branch name (e.g., 'master') or None if detached
    """
    head_path = os.path.join(repo_dir, '.git', 'HEAD')
    
    if not os.path.exists(head_path):
        return None
    
    with open(head_path, 'r') as f:
        content = f.read().strip()
    
    # Check if symbolic reference
    if content.startswith('ref: refs/heads/'):
        return content[16:]  # Extract branch name
    
    # Detached HEAD
    return None


def update_head(repo_dir: str, sha: str):
    """
    Update HEAD to point to a new commit.
    
    This updates the current branch if HEAD is symbolic,
    or updates HEAD directly if detached.
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash of new commit
    """
    head_path = os.path.join(repo_dir, '.git', 'HEAD')
    
    with open(head_path, 'r') as f:
        content = f.read().strip()
    
    if content.startswith('ref: '):
        # Update the branch
        branch_ref = content[5:]
        write_ref(repo_dir, branch_ref, sha)
    else:
        # Update HEAD directly (detached)
        with open(head_path, 'w') as f:
            f.write(sha + '\n')


def list_branches(repo_dir: str) -> list:
    """
    List all branches.
    
    Args:
        repo_dir: Repository root directory
        
    Returns:
        List of branch names
    """
    refs_heads = os.path.join(repo_dir, '.git', 'refs', 'heads')
    
    if not os.path.exists(refs_heads):
        return []
    
    branches = []
    for filename in os.listdir(refs_heads):
        branches.append(filename)
    
    return sorted(branches)


def create_branch(repo_dir: str, name: str, sha: str):
    """
    Create a new branch.
    
    Args:
        repo_dir: Repository root directory
        name: Branch name
        sha: SHA-1 hash to point to
    """
    write_ref(repo_dir, f'refs/heads/{name}', sha)


def delete_branch(repo_dir: str, name: str):
    """
    Delete a branch.
    
    Args:
        repo_dir: Repository root directory
        name: Branch name
    """
    ref_path = os.path.join(repo_dir, '.git', 'refs', 'heads', name)
    
    if os.path.exists(ref_path):
        os.remove(ref_path)


def checkout_branch(repo_dir: str, name: str):
    """
    Checkout a branch (make HEAD point to it).
    
    Args:
        repo_dir: Repository root directory
        name: Branch name
    """
    # Verify branch exists
    branch_sha = read_ref(repo_dir, f'refs/heads/{name}')
    if branch_sha is None:
        raise ValueError(f"Branch '{name}' does not exist")
    
    # Update HEAD to point to branch
    create_symbolic_ref(repo_dir, 'HEAD', f'refs/heads/{name}')


def create_tag(repo_dir: str, name: str, sha: str):
    """
    Create a lightweight tag.
    
    Args:
        repo_dir: Repository root directory
        name: Tag name
        sha: SHA-1 hash to point to
    """
    write_ref(repo_dir, f'refs/tags/{name}', sha)


def list_tags(repo_dir: str) -> list:
    """
    List all tags.
    
    Args:
        repo_dir: Repository root directory
        
    Returns:
        List of tag names
    """
    refs_tags = os.path.join(repo_dir, '.git', 'refs', 'tags')
    
    if not os.path.exists(refs_tags):
        return []
    
    tags = []
    for filename in os.listdir(refs_tags):
        tags.append(filename)
    
    return sorted(tags)
