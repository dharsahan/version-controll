"""
git commit command - Create a commit from staged changes.
"""

import os
import sys
from collections import defaultdict
from pygit.index.index import read_index
from pygit.objects.tree import TreeEntry, create_tree
from pygit.objects.commit import Commit, create_commit
from pygit.refs.refs import read_head, update_head


def build_tree_from_index(repo_dir: str, index) -> str:
    """
    Build tree objects from the index.
    
    This recursively creates tree objects for directories and
    returns the SHA-1 of the root tree.
    
    Args:
        repo_dir: Repository root directory
        index: Index object
        
    Returns:
        SHA-1 hash of root tree
    """
    # Group entries by directory
    # Key: directory path, Value: list of (name, mode, sha)
    trees = defaultdict(list)
    
    for entry in index.entries:
        # Split path into directory and filename
        parts = entry.path.split('/')
        
        if len(parts) == 1:
            # Top-level file
            trees[''].append((parts[0], format_mode(entry.mode), entry.sha))
        else:
            # Nested file
            dirname = '/'.join(parts[:-1])
            filename = parts[-1]
            trees[dirname].append((filename, format_mode(entry.mode), entry.sha))
    
    # Build trees from bottom up
    tree_shas = {}  # dir_path -> tree_sha
    
    # Sort directories by depth (deepest first)
    sorted_dirs = sorted(trees.keys(), key=lambda d: d.count('/'), reverse=True)
    
    for dir_path in sorted_dirs:
        entries = []
        
        for name, mode, sha in trees[dir_path]:
            entries.append(TreeEntry(mode, name, sha))
        
        # Add any subdirectories
        if dir_path:
            prefix = dir_path + '/'
        else:
            prefix = ''
        
        for subdir, subdir_sha in tree_shas.items():
            if subdir.startswith(prefix) and subdir.count('/') == dir_path.count('/') + (1 if dir_path else 0):
                # This is a direct subdirectory
                subdir_name = subdir[len(prefix):].split('/')[0]
                entries.append(TreeEntry('040000', subdir_name, subdir_sha))
        
        # Create tree
        tree_sha = create_tree(repo_dir, entries)
        tree_shas[dir_path] = tree_sha
    
    # Return root tree
    return tree_shas['']


def format_mode(stat_mode: int) -> str:
    """
    Convert stat mode to Git mode string.
    
    Args:
        stat_mode: os.stat() mode value
        
    Returns:
        Git mode string (e.g., '100644', '100755', '040000')
    """
    import stat
    
    if stat.S_ISDIR(stat_mode):
        return '040000'
    elif stat.S_ISLNK(stat_mode):
        return '120000'
    elif stat_mode & stat.S_IXUSR:
        return '100755'  # Executable
    else:
        return '100644'  # Regular file


def get_git_config(key: str, default: str = None) -> str:
    """
    Get a Git configuration value.
    
    Args:
        key: Config key (e.g., 'user.name')
        default: Default value if not found
        
    Returns:
        Config value or default
    """
    import subprocess
    
    try:
        result = subprocess.run(
            ['git', 'config', key],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except:
        pass
    
    return default


def cmd_commit(args):
    """
    Command handler for 'pygit commit'.
    
    This is a porcelain command that creates a commit from staged changes.
    
    Args:
        args: Parsed command-line arguments
            - message: Commit message
            - m: Commit message (short form)
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    # Get commit message
    message = args.message if hasattr(args, 'message') and args.message else None
    if hasattr(args, 'm') and args.m:
        message = args.m
    
    if not message:
        print("Error: commit message required (use -m)", file=sys.stderr)
        return 1
    
    try:
        # Read index
        index = read_index(repo_dir)
        
        if not index.entries:
            print("Error: nothing to commit (index is empty)", file=sys.stderr)
            return 1
        
        # Build tree from index
        tree_sha = build_tree_from_index(repo_dir, index)
        
        # Get parent commit (current HEAD)
        parent_sha = read_head(repo_dir)
        parents = [parent_sha] if parent_sha else []
        
        # Get author info from git config
        author_name = get_git_config('user.name', 'Unknown')
        author_email = get_git_config('user.email', 'unknown@example.com')
        
        # Create commit object
        commit = Commit(
            tree=tree_sha,
            parents=parents,
            author=author_name,
            author_email=author_email,
            message=message
        )
        
        commit_sha = create_commit(repo_dir, commit)
        
        # Update HEAD
        update_head(repo_dir, commit_sha)
        
        # Print summary
        if parents:
            print(f"[{commit_sha[:7]}] {message}")
        else:
            print(f"[root-commit {commit_sha[:7]}] {message}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
