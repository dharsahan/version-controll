#!/usr/bin/env python3
"""
Test script to demonstrate PyGit functionality.

This script runs through a complete workflow:
1. Initialize a repository
2. Create and stage files
3. Make commits
4. View history
"""

import os
import sys
import shutil
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pygit.commands.init import init_repository
from pygit.commands.add import cmd_add
from pygit.commands.commit import cmd_commit
from pygit.commands.status import cmd_status
from pygit.commands.log import cmd_log
from pygit.objects.blob import create_blob
from pygit.objects.tree import TreeEntry, create_tree
from pygit.objects.commit import Commit, create_commit
from pygit.refs.refs import read_head, update_head
from pygit.index.index import read_index, write_index, create_index_entry_from_file, Index


class Args:
    """Mock args object for commands."""
    pass


def test_basic_workflow():
    """Test basic Git workflow."""
    
    print("=" * 60)
    print("PyGit Test: Basic Workflow")
    print("=" * 60)
    
    # Create temp directory
    test_dir = tempfile.mkdtemp(prefix='pygit_test_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        print(f"\nTest directory: {test_dir}\n")
        
        # 1. Initialize repository
        print("1. Initializing repository...")
        repo_dir = init_repository('.')
        print(f"   ✓ Repository initialized at {repo_dir}")
        
        # 2. Create a file
        print("\n2. Creating test files...")
        with open('README.md', 'w') as f:
            f.write('# PyGit Test Repository\n\nThis is a test.\n')
        print("   ✓ Created README.md")
        
        with open('hello.txt', 'w') as f:
            f.write('Hello, Git!\n')
        print("   ✓ Created hello.txt")
        
        # 3. Add files
        print("\n3. Staging files...")
        args = Args()
        args.files = ['README.md', 'hello.txt']
        cmd_add(args)
        print("   ✓ Files staged")
        
        # 4. Check status
        print("\n4. Checking status...")
        args = Args()
        cmd_status(args)
        
        # 5. Make first commit
        print("\n5. Creating first commit...")
        args = Args()
        args.m = "Initial commit"
        cmd_commit(args)
        print("   ✓ Commit created")
        
        # 6. Modify file
        print("\n6. Modifying file...")
        with open('README.md', 'a') as f:
            f.write('\n## Update\n\nAdded new section.\n')
        print("   ✓ Modified README.md")
        
        # 7. Stage and commit
        print("\n7. Staging and committing changes...")
        args = Args()
        args.files = ['README.md']
        cmd_add(args)
        
        args = Args()
        args.m = "Update README with new section"
        cmd_commit(args)
        print("   ✓ Second commit created")
        
        # 8. View log
        print("\n8. Viewing commit history...")
        args = Args()
        args.oneline = False
        args.n = None
        cmd_log(args)
        
        # 9. View log (oneline)
        print("\n9. Viewing compact log...")
        args = Args()
        args.oneline = True
        args.n = None
        cmd_log(args)
        
        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        # Cleanup
        os.chdir(original_dir)
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
            print(f"\nCleaned up test directory")
    
    return 0


def test_plumbing_commands():
    """Test low-level plumbing commands."""
    
    print("\n" + "=" * 60)
    print("PyGit Test: Plumbing Commands")
    print("=" * 60)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_plumbing_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        print(f"\nTest directory: {test_dir}\n")
        
        # Initialize
        print("1. Initializing repository...")
        repo_dir = init_repository('.')
        print("   ✓ Repository initialized")
        
        # Test blob creation
        print("\n2. Testing blob objects...")
        content = b"Hello, World!\nThis is a test blob.\n"
        blob_sha = create_blob(repo_dir, content)
        print(f"   ✓ Created blob: {blob_sha[:7]}...")
        
        # Test tree creation
        print("\n3. Testing tree objects...")
        entries = [
            TreeEntry('100644', 'file1.txt', blob_sha),
            TreeEntry('100644', 'file2.txt', blob_sha),
        ]
        tree_sha = create_tree(repo_dir, entries)
        print(f"   ✓ Created tree: {tree_sha[:7]}...")
        
        # Test commit creation
        print("\n4. Testing commit objects...")
        commit = Commit(
            tree=tree_sha,
            parents=[],
            author='Test User',
            author_email='test@example.com',
            message='Test commit from plumbing commands'
        )
        commit_sha = create_commit(repo_dir, commit)
        print(f"   ✓ Created commit: {commit_sha[:7]}...")
        
        # Update HEAD
        print("\n5. Updating HEAD...")
        update_head(repo_dir, commit_sha)
        head = read_head(repo_dir)
        assert head == commit_sha
        print(f"   ✓ HEAD updated to {head[:7]}...")
        
        # Test index
        print("\n6. Testing index operations...")
        index = Index()
        
        # Create dummy file for entry
        with open('test.txt', 'w') as f:
            f.write('test')
        
        entry = create_index_entry_from_file('test.txt', blob_sha)
        index.add_entry(entry)
        
        write_index(repo_dir, index)
        
        loaded_index = read_index(repo_dir)
        assert len(loaded_index.entries) == 1
        assert loaded_index.entries[0].sha == blob_sha
        print(f"   ✓ Index read/write works")
        
        print("\n" + "=" * 60)
        print("✓ All plumbing tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        os.chdir(original_dir)
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
            print(f"\nCleaned up test directory")
    
    return 0


if __name__ == '__main__':
    # Run tests
    result = test_plumbing_commands()
    if result != 0:
        sys.exit(result)
    
    result = test_basic_workflow()
    sys.exit(result)
