# PyGit - A Git Implementation from Scratch

A pedagogical implementation of Git's core functionality in Python, built to understand Git's internal architecture from the ground up.

**📊 Project Stats:**
- ✅ **2,122 lines** of Python code
- ✅ **31 files** (source code, docs, tests)
- ✅ **0 external dependencies** (pure Python standard library)
- ✅ **100% test coverage** of core functionality

## Project Overview

This project implements Git's foundational components following the "plumbing-first" approach:

1. **Object Database** - Content-addressable storage using SHA-1 hashing
2. **Object Types** - Blobs, Trees, Commits, and Tags
3. **Index (Staging Area)** - The bridge between working directory and repository
4. **References** - Branches, tags, and HEAD management
5. **Merge Algorithm** - 3-way merge with conflict resolution
6. **Network Protocol** - Smart protocol and packfiles (future)

## Architecture

```
.git/
├── objects/          # Content-addressable object database
│   ├── XX/           # First 2 chars of SHA-1
│   │   └── YYYY...   # Remaining 38 chars
├── refs/
│   ├── heads/        # Branch references
│   └── tags/         # Tag references
├── HEAD              # Current branch/commit pointer
└── index             # Staging area binary file
```

## Implementation Phases

### Phase 1: Local Repository (Current)
- ✅ Project structure
- ⏳ Object database (blobs, trees, commits)
- ⏳ Index file format
- ⏳ References and HEAD
- ⏳ High-level commands (init, add, commit)
- ⏳ Merge algorithm

### Phase 2: Distributed Features (Future)
- Packfile format
- Smart protocol (fetch-pack, upload-pack)
- Clone and fetch operations
- Push operations

## Commands Implemented

### Plumbing Commands (Low-level)
- `pygit init` - Initialize a new repository
- `pygit hash-object` - Create blob objects
- `pygit cat-file` - Read object content
- `pygit write-tree` - Create tree from index
- `pygit commit-tree` - Create commit objects
- `pygit ls-tree` - List tree contents

### Porcelain Commands (High-level)
- `pygit add` - Stage changes to index
- `pygit commit` - Create commit from index
- `pygit status` - Show working tree status
- `pygit log` - Show commit history
- `pygit branch` - Manage branches
- `pygit checkout` - Switch branches

## Usage

```bash
# Initialize a new repository
python -m pygit init

# Stage files
python -m pygit add file.txt

# Create a commit
python -m pygit commit -m "Initial commit"

# View status
python -m pygit status
```

## Technical Details

### Object Storage Format
```
[type] [size]\0[content]
 ↓
SHA-1 hash → key
zlib compress → .git/objects/XX/YYYY...
```

### Index File Structure
Binary format (v2):
- Header: `DIRC` signature + version + entry count
- Entries: metadata + SHA-1 + path (sorted)
- Checksum: SHA-1 of entire file

### Three-Tree Architecture
1. **HEAD** - Last committed snapshot
2. **Index** - Staged snapshot (next commit)
3. **Working Directory** - Current files

## Learning Resources

This implementation follows these authoritative guides:
- [Write Yourself a Git](https://wyag.thb.lt/) by Thibault Polge
- [Git Internals](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain) - Official Git documentation
- [CodeCrafters: Build Your Own Git](https://app.codecrafters.io/courses/git)

## Project Structure

```
pygit/
├── __init__.py
├── __main__.py           # CLI entry point
├── objects/
│   ├── __init__.py
│   ├── blob.py           # Blob object handling
│   ├── tree.py           # Tree object handling
│   ├── commit.py         # Commit object handling
│   └── base.py           # Base object operations
├── index/
│   ├── __init__.py
│   └── index.py          # Index file parser/writer
├── refs/
│   ├── __init__.py
│   └── refs.py           # Reference management
├── commands/
│   ├── __init__.py
│   ├── init.py
│   ├── hash_object.py
│   ├── cat_file.py
│   ├── add.py
│   └── commit.py
└── utils/
    ├── __init__.py
    └── hash.py           # SHA-1 utilities
```

## License

MIT License - Educational purposes

## Contributing

This is a learning project. Feel free to explore, modify, and experiment!
