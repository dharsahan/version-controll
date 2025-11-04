"""
git cat-file command - Display object content.
"""

import os
import sys
from pygit.objects.base import read_object
from pygit.objects.tree import read_tree
from pygit.objects.commit import read_commit


def cmd_cat_file(args):
    """
    Command handler for 'pygit cat-file'.
    
    This is a plumbing command that displays the content of objects.
    
    Args:
        args: Parsed command-line arguments
            - type: Show object type
            - size: Show object size
            - pretty: Pretty-print object
            - object: SHA-1 hash
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    if not args.object:
        print("Error: object required", file=sys.stderr)
        return 1
    
    try:
        obj_type, content = read_object(repo_dir, args.object)
        
        if args.type:
            print(obj_type)
        elif args.size:
            print(len(content))
        elif args.pretty or args.p:
            # Pretty-print based on type
            if obj_type == 'blob':
                sys.stdout.buffer.write(content)
            elif obj_type == 'tree':
                entries = read_tree(repo_dir, args.object)
                for entry in entries:
                    # Format: mode type sha\tpath
                    type_name = 'tree' if entry.mode == '040000' else 'blob'
                    print(f"{entry.mode} {type_name} {entry.sha}\t{entry.path}")
            elif obj_type == 'commit':
                sys.stdout.buffer.write(content)
            else:
                sys.stdout.buffer.write(content)
        else:
            # Default: print raw content
            sys.stdout.buffer.write(content)
        
        return 0
        
    except FileNotFoundError:
        print(f"Error: object {args.object} not found", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
