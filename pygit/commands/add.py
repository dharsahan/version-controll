"""
git add command - Stage files to the index.
"""

import os
import sys
from pathlib import Path
from pygit.index.index import read_index, write_index, create_index_entry_from_file
from pygit.objects.blob import create_blob_from_file


def cmd_add(args):
    """
    Command handler for 'pygit add'.
    
    This is a porcelain command that stages files for commit by:
    1. Creating blob objects from file content
    2. Updating the index with new entries
    
    Args:
        args: Parsed command-line arguments
            - files: List of file paths to add
    """
    repo_dir = os.getcwd()
    
    # Verify we're in a git repository
    if not os.path.exists(os.path.join(repo_dir, '.git')):
        print("Error: not a git repository", file=sys.stderr)
        return 1
    
    if not args.files:
        print("Error: no files specified", file=sys.stderr)
        return 1
    
    try:
        # Read current index
        index = read_index(repo_dir)
        
        # Process each file
        for file_path in args.files:
            # Convert to relative path from repo root
            abs_path = os.path.abspath(file_path)
            
            # Check if file exists
            if not os.path.exists(abs_path):
                print(f"Error: file '{file_path}' not found", file=sys.stderr)
                continue
            
            # Skip directories for now (TODO: recursive add)
            if os.path.isdir(abs_path):
                print(f"Skipping directory: {file_path}", file=sys.stderr)
                continue
            
            # Get relative path from repo root
            try:
                rel_path = os.path.relpath(abs_path, repo_dir)
            except ValueError:
                print(f"Error: file '{file_path}' is outside repository", file=sys.stderr)
                continue
            
            # Create blob object
            sha = create_blob_from_file(repo_dir, abs_path)
            
            # Create index entry
            entry = create_index_entry_from_file(rel_path, sha)
            
            # Add to index
            index.add_entry(entry)
            
            print(f"add '{rel_path}'")
        
        # Write updated index
        write_index(repo_dir, index)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
