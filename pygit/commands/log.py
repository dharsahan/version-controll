"""
git log command - Show commit history.
"""

import os
import sys
from datetime import datetime
from pygit.refs.refs import read_head
from pygit.objects.commit import read_commit


def format_timestamp(timestamp: int, timezone: str) -> str:
    """
    Format a Unix timestamp for display.
    
    Args:
        timestamp: Unix timestamp
        timezone: Timezone string (e.g., '+0000')
        
    Returns:
        Formatted date string
    """
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime('%a %b %d %H:%M:%S %Y') + ' ' + timezone


def cmd_log(args):
    """
    Command handler for 'pygit log'.
    
    Shows commit history from HEAD backwards.
    
    Args:
        args: Parsed command-line arguments
            - oneline: Show one line per commit
            - n: Number of commits to show
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    try:
        # Start from HEAD
        commit_sha = read_head(repo_dir)
        
        if not commit_sha:
            print("Error: no commits yet", file=sys.stderr)
            return 1
        
        # Get options
        oneline = hasattr(args, 'oneline') and args.oneline
        max_count = args.n if hasattr(args, 'n') and args.n else None
        
        count = 0
        visited = set()
        
        # Walk the commit graph
        while commit_sha:
            if commit_sha in visited:
                break
            visited.add(commit_sha)
            
            # Stop if we've reached max count
            if max_count and count >= max_count:
                break
            count += 1
            
            # Read commit
            commit = read_commit(repo_dir, commit_sha)
            
            if oneline:
                # One-line format
                message_line = commit.message.split('\n')[0]
                print(f"{commit_sha[:7]} {message_line}")
            else:
                # Full format
                print(f"commit {commit_sha}")
                print(f"Author: {commit.author} <{commit.author_email}>")
                print(f"Date:   {format_timestamp(commit.author_time, commit.author_tz)}")
                print()
                
                # Indent message
                for line in commit.message.split('\n'):
                    print(f"    {line}")
                print()
            
            # Move to parent
            if commit.parents:
                commit_sha = commit.parents[0]
            else:
                commit_sha = None
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
