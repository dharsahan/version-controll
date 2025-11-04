#!/usr/bin/env python3
"""
Advanced PyGit examples demonstrating internal APIs.
"""

import os
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pygit.objects.blob import create_blob
from pygit.objects.tree import TreeEntry, create_tree, read_tree
from pygit.objects.commit import Commit, create_commit, read_commit
from pygit.objects.base import read_object
from pygit.refs.refs import read_head, update_head, create_branch, list_branches
from pygit.index.index import Index, IndexEntry, write_index, read_index
from pygit.commands.init import init_repository


def example_1_manual_objects():
    """
    Example 1: Manually create objects without using add/commit commands.
    
    This demonstrates the low-level plumbing operations.
    """
    print("=" * 70)
    print("Example 1: Manual Object Creation (Plumbing)")
    print("=" * 70)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_example1_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Initialize
        print("\n1. Initialize repository")
        init_repository('.')
        print(f"   Repository: {test_dir}")
        
        # Create blobs
        print("\n2. Create blob objects")
        blob1_sha = create_blob('.', b'File 1 content\n')
        blob2_sha = create_blob('.', b'File 2 content\n')
        blob3_sha = create_blob('.', b'Nested file content\n')
        print(f"   blob1: {blob1_sha[:10]}...")
        print(f"   blob2: {blob2_sha[:10]}...")
        print(f"   blob3: {blob3_sha[:10]}...")
        
        # Create nested tree
        print("\n3. Create tree objects")
        nested_entries = [
            TreeEntry('100644', 'nested.txt', blob3_sha)
        ]
        nested_tree_sha = create_tree('.', nested_entries)
        print(f"   Nested tree: {nested_tree_sha[:10]}...")
        
        # Create root tree
        root_entries = [
            TreeEntry('100644', 'file1.txt', blob1_sha),
            TreeEntry('100644', 'file2.txt', blob2_sha),
            TreeEntry('040000', 'subdir', nested_tree_sha),
        ]
        root_tree_sha = create_tree('.', root_entries)
        print(f"   Root tree: {root_tree_sha[:10]}...")
        
        # Create commit
        print("\n4. Create commit object")
        commit = Commit(
            tree=root_tree_sha,
            parents=[],
            author='Manual Builder',
            author_email='builder@example.com',
            message='Manually constructed commit\n\nCreated using plumbing commands.'
        )
        commit_sha = create_commit('.', commit)
        print(f"   Commit: {commit_sha[:10]}...")
        
        # Update HEAD
        print("\n5. Update HEAD")
        update_head('.', commit_sha)
        print(f"   HEAD -> {commit_sha[:10]}...")
        
        # Verify by reading back
        print("\n6. Verify objects")
        read_commit_obj = read_commit('.', commit_sha)
        print(f"   Author: {read_commit_obj.author}")
        print(f"   Message: {read_commit_obj.message.splitlines()[0]}")
        
        root_tree = read_tree('.', root_tree_sha)
        print(f"   Root tree entries: {len(root_tree)}")
        for entry in root_tree:
            print(f"     - {entry.mode} {entry.path}")
        
        print("\n✓ Manual object creation complete!")
        
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


def example_2_index_manipulation():
    """
    Example 2: Direct index manipulation.
    
    This shows how to work with the index without using git add.
    """
    print("\n" + "=" * 70)
    print("Example 2: Index Manipulation")
    print("=" * 70)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_example2_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Initialize
        print("\n1. Initialize repository")
        init_repository('.')
        
        # Create some files
        print("\n2. Create test files")
        files = {
            'a.txt': b'Content A',
            'b.txt': b'Content B',
            'c.txt': b'Content C',
        }
        
        for filename, content in files.items():
            with open(filename, 'wb') as f:
                f.write(content)
        
        # Create index manually
        print("\n3. Build index manually")
        index = Index()
        
        for filename, content in files.items():
            # Create blob
            blob_sha = create_blob('.', content)
            
            # Create index entry
            st = os.stat(filename)
            entry = IndexEntry(
                ctime_s=int(st.st_ctime),
                ctime_n=0,
                mtime_s=int(st.st_mtime),
                mtime_n=0,
                dev=st.st_dev,
                ino=st.st_ino,
                mode=st.st_mode,
                uid=st.st_uid,
                gid=st.st_gid,
                size=st.st_size,
                sha=blob_sha,
                flags=len(filename),
                path=filename
            )
            
            index.add_entry(entry)
            print(f"   Added: {filename} -> {blob_sha[:10]}...")
        
        # Write index
        print("\n4. Write index to disk")
        write_index('.', index)
        
        # Read it back
        print("\n5. Read index back")
        loaded_index = read_index('.')
        print(f"   Entries: {len(loaded_index.entries)}")
        
        for entry in loaded_index.entries:
            print(f"   - {entry.path}: {entry.sha[:10]}... (size: {entry.size})")
        
        # Serialize and show size
        data = index.to_bytes()
        print(f"\n6. Index file size: {len(data)} bytes")
        
        print("\n✓ Index manipulation complete!")
        
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


def example_3_commit_history():
    """
    Example 3: Build a commit history programmatically.
    
    This shows how to create a chain of commits.
    """
    print("\n" + "=" * 70)
    print("Example 3: Building Commit History")
    print("=" * 70)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_example3_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Initialize
        print("\n1. Initialize repository")
        init_repository('.')
        
        # Create a series of commits
        print("\n2. Create commit history")
        
        parent_sha = None
        
        for i in range(1, 4):
            print(f"\n   Commit {i}:")
            
            # Create blob
            content = f"Version {i} content\n".encode()
            blob_sha = create_blob('.', content)
            print(f"     Blob: {blob_sha[:10]}...")
            
            # Create tree
            entries = [
                TreeEntry('100644', 'version.txt', blob_sha)
            ]
            tree_sha = create_tree('.', entries)
            print(f"     Tree: {tree_sha[:10]}...")
            
            # Create commit
            commit = Commit(
                tree=tree_sha,
                parents=[parent_sha] if parent_sha else [],
                author='History Builder',
                author_email='history@example.com',
                message=f'Commit {i}: Update version'
            )
            commit_sha = create_commit('.', commit)
            print(f"     Commit: {commit_sha[:10]}...")
            
            # This becomes the parent for next commit
            parent_sha = commit_sha
        
        # Update HEAD to last commit
        print(f"\n3. Update HEAD to latest commit")
        update_head('.', parent_sha)
        
        # Walk the history
        print(f"\n4. Walk commit history")
        current = parent_sha
        count = 0
        
        while current:
            count += 1
            commit = read_commit('.', current)
            print(f"   {count}. {current[:10]}... - {commit.message.splitlines()[0]}")
            
            # Move to parent
            current = commit.parents[0] if commit.parents else None
        
        print("\n✓ Commit history complete!")
        
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


def example_4_content_deduplication():
    """
    Example 4: Demonstrate content deduplication.
    
    This shows that identical content is stored only once.
    """
    print("\n" + "=" * 70)
    print("Example 4: Content Deduplication")
    print("=" * 70)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_example4_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Initialize
        print("\n1. Initialize repository")
        init_repository('.')
        
        # Create identical content multiple times
        print("\n2. Create multiple blobs with same content")
        content = b'Identical content\n'
        
        sha1 = create_blob('.', content)
        sha2 = create_blob('.', content)
        sha3 = create_blob('.', content)
        
        print(f"   SHA 1: {sha1}")
        print(f"   SHA 2: {sha2}")
        print(f"   SHA 3: {sha3}")
        
        if sha1 == sha2 == sha3:
            print("\n   ✓ All SHAs are identical!")
            print("   ✓ Content stored only ONCE!")
        
        # Count objects
        objects_dir = '.git/objects'
        object_count = 0
        for root, dirs, files in os.walk(objects_dir):
            # Skip pack and info directories
            if 'pack' in root or 'info' in root:
                continue
            object_count += len(files)
        
        print(f"\n3. Object count in database: {object_count}")
        print(f"   (Should be 1, not 3)")
        
        # Now create different content
        print("\n4. Create blobs with different content")
        sha_a = create_blob('.', b'Content A\n')
        sha_b = create_blob('.', b'Content B\n')
        sha_c = create_blob('.', b'Content C\n')
        
        print(f"   SHA A: {sha_a[:10]}...")
        print(f"   SHA B: {sha_b[:10]}...")
        print(f"   SHA C: {sha_c[:10]}...")
        
        if len({sha_a, sha_b, sha_c}) == 3:
            print("\n   ✓ All different!")
        
        # Count again
        object_count = 0
        for root, dirs, files in os.walk(objects_dir):
            if 'pack' in root or 'info' in root:
                continue
            object_count += len(files)
        
        print(f"\n5. Object count now: {object_count}")
        print(f"   (1 from step 2 + 3 new = 4 total)")
        
        print("\n✓ Deduplication demonstration complete!")
        
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


def example_5_object_inspection():
    """
    Example 5: Inspect raw object storage.
    
    This shows the actual bytes stored on disk.
    """
    print("\n" + "=" * 70)
    print("Example 5: Raw Object Inspection")
    print("=" * 70)
    
    test_dir = tempfile.mkdtemp(prefix='pygit_example5_')
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Initialize
        print("\n1. Initialize repository")
        init_repository('.')
        
        # Create a blob
        print("\n2. Create a blob")
        content = b'Hello, PyGit!\n'
        sha = create_blob('.', content)
        print(f"   Content: {content.decode()}")
        print(f"   SHA-1: {sha}")
        
        # Find the file
        obj_path = f'.git/objects/{sha[:2]}/{sha[2:]}'
        print(f"\n3. Object file location")
        print(f"   Path: {obj_path}")
        
        # Read raw compressed data
        with open(obj_path, 'rb') as f:
            compressed = f.read()
        
        print(f"   Compressed size: {len(compressed)} bytes")
        
        # Decompress
        import zlib
        decompressed = zlib.decompress(compressed)
        
        print(f"\n4. Decompressed data")
        print(f"   Size: {len(decompressed)} bytes")
        print(f"   Raw bytes: {decompressed[:50]}...")
        
        # Parse header
        null_idx = decompressed.index(b'\x00')
        header = decompressed[:null_idx].decode('ascii')
        content_back = decompressed[null_idx + 1:]
        
        print(f"\n5. Parsed object")
        print(f"   Header: '{header}'")
        print(f"   Content: {content_back}")
        
        # Verify
        obj_type, obj_content = read_object('.', sha)
        print(f"\n6. Verification")
        print(f"   Type: {obj_type}")
        print(f"   Content matches: {obj_content == content}")
        
        print("\n✓ Raw object inspection complete!")
        
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


if __name__ == '__main__':
    print("\nPyGit Advanced Examples")
    print("=" * 70)
    
    # Run examples
    example_1_manual_objects()
    example_2_index_manipulation()
    example_3_commit_history()
    example_4_content_deduplication()
    example_5_object_inspection()
    
    print("\n" + "=" * 70)
    print("All examples completed successfully!")
    print("=" * 70)
