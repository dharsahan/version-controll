# PyGit Quick Reference

## Commands

### Repository Management
```bash
python -m pygit init [path]              # Initialize repository
python -m pygit status                   # Show working tree status
```

### Staging Changes
```bash
python -m pygit add <files...>           # Stage files
```

### Committing
```bash
python -m pygit commit -m "message"      # Create commit
```

### Viewing History
```bash
python -m pygit log                      # Show full history
python -m pygit log --oneline            # Compact format
python -m pygit log -n 5                 # Last 5 commits
```

### Plumbing (Low-level)
```bash
python -m pygit hash-object -w <file>    # Create blob
python -m pygit hash-object --stdin      # Read from stdin
python -m pygit cat-file -p <sha>        # Show content
python -m pygit cat-file -t <sha>        # Show type
python -m pygit cat-file -s <sha>        # Show size
```

## Object Format

### Blob
```
blob [size]\0[content]
```

### Tree (binary)
```
[mode] [filename]\0[20-byte SHA-1]
[mode] [filename]\0[20-byte SHA-1]
...
```

### Commit
```
tree [sha]
parent [sha]
author [name] <[email]> [timestamp] [tz]
committer [name] <[email]> [timestamp] [tz]

[message]
```

## File Modes

| Mode   | Type       | Description          |
|--------|------------|----------------------|
| 040000 | Directory  | Subdirectory (tree)  |
| 100644 | File       | Regular file         |
| 100755 | File       | Executable file      |
| 120000 | Link       | Symbolic link        |

## Directory Structure

```
.git/
├── objects/          # Object database
│   └── XX/          # First 2 chars of SHA
│       └── YYYY...  # Remaining 38 chars
├── refs/
│   ├── heads/       # Branches
│   └── tags/        # Tags
├── HEAD             # Current branch/commit
├── index            # Staging area (binary)
└── config           # Configuration
```

## Index Format

```
Header (12 bytes):
  - 'DIRC' signature
  - Version (4 bytes)
  - Entry count (4 bytes)

Entry (62+ bytes):
  - ctime, mtime (8+8 bytes)
  - dev, ino (4+4 bytes)
  - mode, uid, gid (4+4+4 bytes)
  - size (4 bytes)
  - SHA-1 (20 bytes)
  - flags (2 bytes)
  - path (null-terminated)
  - padding (to 8-byte boundary)

Checksum (20 bytes):
  - SHA-1 of file
```

## Workflow

```
Working Dir
    ↓ add
  Index
    ↓ commit
 Objects
    ↓
   HEAD
```

## SHA-1 Calculation

```python
import hashlib

content = b"Hello, World!"
header = f"blob {len(content)}\0".encode()
full = header + content
sha = hashlib.sha1(full).hexdigest()
```

## Common Patterns

### Create repository
```bash
mkdir myproject && cd myproject
python -m pygit init
```

### Add and commit
```bash
echo "content" > file.txt
python -m pygit add file.txt
python -m pygit commit -m "Add file"
```

### View object
```bash
SHA=$(python -m pygit log --oneline | head -1 | cut -d' ' -f1)
python -m pygit cat-file -p $SHA
```

### Inspect index
```python
from pygit.index.index import read_index
index = read_index('.')
for e in index.entries:
    print(f"{e.path}: {e.sha[:7]}")
```

## Python API

```python
# Objects
from pygit.objects.blob import create_blob
from pygit.objects.tree import TreeEntry, create_tree
from pygit.objects.commit import Commit, create_commit

# Create blob
sha = create_blob('.', b'content')

# Create tree
entries = [TreeEntry('100644', 'file.txt', sha)]
tree_sha = create_tree('.', entries)

# Create commit
commit = Commit(
    tree=tree_sha,
    parents=[],
    author='Name',
    author_email='email@example.com',
    message='Message'
)
commit_sha = create_commit('.', commit)

# References
from pygit.refs.refs import update_head
update_head('.', commit_sha)

# Index
from pygit.index.index import read_index, write_index
index = read_index('.')
write_index('.', index)
```

## Testing

```bash
python test_pygit.py                     # Run all tests
```

## Debugging

```bash
# View raw object
python3 -c "
import zlib
with open('.git/objects/XX/YY...', 'rb') as f:
    print(zlib.decompress(f.read()))
"

# Count objects
find .git/objects -type f | wc -l

# List all commits
python -m pygit log --oneline
```

## Architecture

### Three Trees
1. **HEAD** - Last commit
2. **Index** - Staged changes
3. **Working Directory** - Current files

### Commands
- `add`: Working → Index
- `commit`: Index → HEAD
- `checkout`: HEAD → Working

### Merkle DAG
```
Commit C
├─ tree T
│  ├─ blob B1
│  └─ tree T2
│     └─ blob B2
└─ parent Commit B
```

## Tips

- Use abbreviated SHAs (min 4 chars)
- Objects are immutable once written
- Index is the cache for status checks
- Branches are just 41-byte files
- Same content = same SHA = stored once

## Limitations

Current version:
- ✅ Local operations
- ✅ Commits and history
- ❌ Merging
- ❌ Branching (files exist, commands WIP)
- ❌ Remote operations
- ❌ Packfiles

## Resources

- `README.md` - Overview
- `ARCHITECTURE.md` - Internal design
- `USAGE.md` - Complete guide
- `PROJECT_SUMMARY.md` - What's built

## Help

```bash
python -m pygit --help               # Main help
python -m pygit <command> --help     # Command help
```
