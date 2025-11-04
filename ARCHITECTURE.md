# PyGit Architecture Guide

## Overview

This document explains the internal architecture of PyGit, following the design principles outlined in "Deconstructing Git: A Foundational Guide to Building a Content-Addressable Version Control System."

## Core Components

### 1. Object Database (`pygit/objects/`)

The foundation of Git is a content-addressable key-value store where:
- **Key**: SHA-1 hash of content
- **Value**: The actual content (compressed with zlib)

#### Object Types

**Blob (`blob.py`)**
- Stores raw file content
- No metadata (no filename, path, or permissions)
- Format: `blob [size]\0[content]`

**Tree (`tree.py`)**
- Represents a directory snapshot
- Contains list of entries: `[mode] [path]\0[20-byte SHA-1]`
- Each entry points to a blob (file) or another tree (subdirectory)
- Binary format for storage efficiency

**Commit (`commit.py`)**
- Represents a snapshot with metadata
- ASCII format:
  ```
  tree [sha]
  parent [sha]
  author [name] <[email]> [timestamp] [timezone]
  committer [name] <[email]> [timestamp] [timezone]
  
  [commit message]
  ```

### 2. The Index (`pygit/index/`)

The index (`.git/index`) is the "staging area" - the bridge between the working directory and the repository.

#### Purpose
1. **Caching**: Stores file metadata for fast status checks
2. **Staging**: Holds the snapshot for the next commit
3. **Merge Resolution**: Tracks conflict stages

#### Binary Format
```
Header (12 bytes):
  - Signature: 'DIRC'
  - Version: 2
  - Entry count

Entries (variable):
  - Timestamps (ctime, mtime)
  - Device, inode
  - Mode, uid, gid
  - File size
  - SHA-1 hash (20 bytes)
  - Flags (includes stage bits)
  - Path (null-terminated)
  - Padding to 8-byte boundary

Checksum (20 bytes):
  - SHA-1 of entire file
```

#### Three-Tree Architecture

Git's workflow is based on three "trees":

1. **HEAD**: Last committed snapshot
2. **Index**: Staged snapshot (next commit)
3. **Working Directory**: Current files

Commands move data between these:
- `add`: Working Dir → Index
- `commit`: Index → HEAD
- `status`: Compare all three

### 3. References (`pygit/refs/`)

References are human-readable pointers to commits.

#### Structure
```
.git/refs/
├── heads/        # Branches
│   └── master
└── tags/         # Tags
```

#### HEAD
The special reference that indicates current position:
- **Symbolic**: `ref: refs/heads/master` (on a branch)
- **Detached**: `a1b2c3d...` (direct commit hash)

#### Why Branches are "Cheap"
Creating a branch is just writing a 41-byte file with a commit hash. No copying involved.

### 4. Commands (`pygit/commands/`)

#### Plumbing (Low-level)
- `hash-object`: Create blobs
- `cat-file`: Read objects
- `write-tree`: Create trees
- `commit-tree`: Create commits

#### Porcelain (High-level)
- `init`: Initialize repository
- `add`: Stage changes
- `commit`: Create commits
- `status`: Show changes
- `log`: View history

## Data Flow

### Adding a File

```
1. File created in working directory
   ↓
2. `git add file.txt`
   ↓
3. Content → SHA-1 hash → blob object
   ↓
4. Blob stored in .git/objects/XX/YYYY...
   ↓
5. Index entry created with:
   - File metadata (mtime, size, etc.)
   - Blob SHA-1
   - Path
   ↓
6. Index written to .git/index
```

### Making a Commit

```
1. `git commit -m "message"`
   ↓
2. Read .git/index
   ↓
3. Build tree objects from index entries
   - Group by directory
   - Create trees bottom-up
   - Result: root tree SHA-1
   ↓
4. Create commit object:
   - tree: root tree SHA-1
   - parent: current HEAD
   - author/committer info
   - message
   ↓
5. Write commit to .git/objects/
   ↓
6. Update HEAD reference:
   - If on branch: update .git/refs/heads/[branch]
   - If detached: update .git/HEAD
```

### Status Check (Fast!)

```
1. Read HEAD commit
2. Read index file
3. Compare index vs HEAD (Changes to be committed)
   - Different SHA-1? → Modified
   - In index, not HEAD? → New
   - In HEAD, not index? → Deleted
4. Compare working dir vs index (Changes not staged)
   - Check metadata first (mtime, size)
   - Only hash if metadata changed
```

## Merkle DAG Structure

Git's history forms a Merkle Directed Acyclic Graph:

```
Commit C
├─ tree: T1 ──┬─ blob: B1 (README.md)
│             ├─ blob: B2 (main.py)
│             └─ tree: T2 (src/)
│                 └─ blob: B3 (module.py)
└─ parent: Commit B
```

**Properties:**
- Changing any blob changes its parent tree's hash
- Changing a tree changes its parent commit's hash
- History is cryptographically verifiable
- Content deduplication is automatic

## Storage Optimization

### Deduplication
Same content → same SHA-1 → stored once

### Compression
All objects are zlib-compressed

### Packfiles (Future)
Bundle many objects into single file with delta compression

## Key Algorithms

### Object Hashing
```python
def hash_object(type, content):
    header = f"{type} {len(content)}\0"
    full_data = header + content
    sha1 = hashlib.sha1(full_data).hexdigest()
    compressed = zlib.compress(full_data)
    return sha1, compressed
```

### Tree Building from Index
```python
def build_tree_from_index(index):
    # Group entries by directory
    # Create trees bottom-up
    # Return root tree SHA-1
```

### 3-Way Merge (Future)
```
Base (O)
├─ Ours (A)
└─ Theirs (B)

Result = apply(diff(O,A) + diff(O,B))
```

## Implementation Notes

### Design Choices

1. **Pure Python**: No external dependencies
2. **Standard Library Only**: Uses `hashlib`, `zlib`, `struct`, `os`
3. **Binary Formats**: Follows Git specs exactly
4. **Plumbing First**: Build low-level commands, then compose

### Limitations

Current implementation:
- ✅ Local repository operations
- ✅ Object database (blobs, trees, commits)
- ✅ Index (staging area)
- ✅ References (branches, HEAD)
- ✅ Basic commands (init, add, commit, status, log)
- ❌ Merge operations
- ❌ Network protocols (fetch, push, clone)
- ❌ Packfiles
- ❌ Hooks
- ❌ Submodules

### Testing

Run the test suite:
```bash
python test_pygit.py
```

This tests:
1. Plumbing commands (blob, tree, commit creation)
2. Index read/write
3. Full workflow (init, add, commit, log)

## Further Reading

### Official Git Documentation
- [Git Internals](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain)
- [Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)
- [Pack Format](https://git-scm.com/docs/pack-format)

### Tutorial Implementations
- [Write Yourself a Git (wyag)](https://wyag.thb.lt/)
- [ugit](https://github.com/joeshang/ugit)
- [CodeCrafters Git Challenge](https://app.codecrafters.io/courses/git)

### Production Implementations
- [go-git](https://github.com/go-git/go-git) - Pure Go implementation
- [libgit2](https://libgit2.org/) - Portable C implementation

## Exercises

### Beginner
1. Add a `pygit ls-tree` command to list tree contents
2. Implement abbreviated hash resolution
3. Add recursive directory support to `add`

### Intermediate
4. Implement `pygit diff` to show changes
5. Add `pygit branch` command
6. Implement `pygit checkout` (without merge)

### Advanced
7. Implement 3-way merge algorithm
8. Add packfile generation (`gc`)
9. Implement fetch protocol
10. Build a web-based repository viewer

## Glossary

- **Blob**: Binary Large Object - stores file content
- **Tree**: Directory listing - maps names to SHAs
- **Commit**: Snapshot + metadata + parent pointers
- **Index**: Staging area / cache
- **Reference**: Human-readable name for a commit
- **HEAD**: Pointer to current branch or commit
- **SHA-1**: 160-bit cryptographic hash (40 hex chars)
- **Plumbing**: Low-level commands
- **Porcelain**: High-level user commands
- **Merkle DAG**: Tree where each node's hash includes children's hashes
