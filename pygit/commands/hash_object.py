"""
git hash-object command - Create blob objects.
"""

import os
import sys
from pygit.objects.blob import create_blob_from_file, create_blob


def cmd_hash_object(args):
    """
    Command handler for 'pygit hash-object'.
    
    This is a plumbing command that computes the SHA-1 hash of a file
    and optionally writes it to the object database.
    
    Args:
        args: Parsed command-line arguments
            - file: Path to file
            - w: Write to database (default: False)
            - stdin: Read from stdin (default: False)
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    try:
        if args.stdin:
            # Read from stdin
            content = sys.stdin.buffer.read()
            
            if args.w:
                sha = create_blob(repo_dir, content)
            else:
                # Just compute hash without writing
                from pygit.utils.hash import hash_object_content
                sha, _ = hash_object_content('blob', content)
        else:
            # Read from file
            if not args.file:
                print("Error: must specify file or use --stdin", file=sys.stderr)
                return 1
            
            if not os.path.exists(args.file):
                print(f"Error: file '{args.file}' not found", file=sys.stderr)
                return 1
            
            if args.w:
                sha = create_blob_from_file(repo_dir, args.file)
            else:
                # Just compute hash without writing
                with open(args.file, 'rb') as f:
                    content = f.read()
                from pygit.utils.hash import hash_object_content
                sha, _ = hash_object_content('blob', content)
        
        print(sha)
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
