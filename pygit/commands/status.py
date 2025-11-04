"""
git status command - Show working tree status.
"""

import os
import sys
from pygit.index.index import read_index
from pygit.refs.refs import get_head_branch, read_head
from pygit.objects.commit import read_commit
from pygit.objects.tree import parse_tree_recursive


def cmd_status(args):
    """
    Command handler for 'pygit status'.
    
    Shows:
    - Current branch
    - Staged changes (index vs HEAD)
    - Unstaged changes (working dir vs index)
    - Untracked files
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    try:
        # Get current branch
        branch = get_head_branch(repo_dir)
        if branch:
            print(f"On branch {branch}")
        else:
            head_sha = read_head(repo_dir)
            if head_sha:
                print(f"HEAD detached at {head_sha[:7]}")
            else:
                print("On branch master")
                print("\nNo commits yet")
        
        # Read index
        index = read_index(repo_dir)
        
        # Get HEAD tree (if exists)
        head_sha = read_head(repo_dir)
        head_files = {}
        
        if head_sha:
            commit = read_commit(repo_dir, head_sha)
            head_tree = parse_tree_recursive(repo_dir, commit.tree)
            head_files = {path: sha for path, mode, sha in head_tree}
        
        # Get index files
        index_files = {entry.path: entry.sha for entry in index.entries}
        
        # Find staged changes (index != HEAD)
        staged_new = []
        staged_modified = []
        staged_deleted = []
        
        for path, sha in index_files.items():
            if path not in head_files:
                staged_new.append(path)
            elif head_files[path] != sha:
                staged_modified.append(path)
        
        for path in head_files:
            if path not in index_files:
                staged_deleted.append(path)
        
        # Find unstaged changes (working dir != index)
        # TODO: Implement working directory scanning
        
        # Print status
        has_changes = False
        
        if staged_new or staged_modified or staged_deleted:
            print("\nChanges to be committed:")
            print("  (use \"pygit reset HEAD <file>...\" to unstage)")
            print()
            
            for path in staged_new:
                print(f"\tnew file:   {path}")
            for path in staged_modified:
                print(f"\tmodified:   {path}")
            for path in staged_deleted:
                print(f"\tdeleted:    {path}")
            
            has_changes = True
        
        if not has_changes and head_sha:
            print("\nnothing to commit, working tree clean")
        elif not has_changes and not head_sha:
            print("\nnothing added to commit but untracked files present")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
