# PyGit Usage Guide

## Quick Start

PyGit is a Git implementation built from scratch in Python. Use it just like Git!

### Installation

No installation needed! Just clone or download the repository:

```bash
cd /path/to/pygit
```

### Basic Workflow

#### 1. Initialize a Repository

```bash
python -m pygit init
```

This creates a `.git` directory with:
- `objects/` - Object database
- `refs/heads/` - Branches
- `refs/tags/` - Tags  
- `HEAD` - Current branch pointer
- `config` - Configuration

#### 2. Create Files

```bash
echo "# My Project" > README.md
echo "print('Hello, World!')" > main.py
```

#### 3. Stage Files

```bash
python -m pygit add README.md main.py
```

This:
- Creates blob objects for file content
- Updates the index with file metadata
- Stores objects in `.git/objects/`

#### 4. Check Status

```bash
python -m pygit status
```

Shows:
- Current branch
- Staged changes (index vs HEAD)
- Modified files (working dir vs index)

#### 5. Commit Changes

```bash
python -m pygit commit -m "Initial commit"
```

This:
- Builds tree objects from index
- Creates a commit object
- Updates HEAD reference

#### 6. View History

```bash
# Full log
python -m pygit log

# Compact log
python -m pygit log --oneline

# Limited entries
python -m pygit log -n 5
```

## Advanced Usage

### Plumbing Commands

These are low-level commands that expose Git's internals:

#### Create a Blob

```bash
# From file
python -m pygit hash-object -w myfile.txt

# From stdin
echo "Hello" | python -m pygit hash-object -w --stdin

# Just compute hash (don't write)
python -m pygit hash-object myfile.txt
```

#### Inspect Objects

```bash
# Show content
python -m pygit cat-file -p <sha>

# Show type
python -m pygit cat-file -t <sha>

# Show size
python -m pygit cat-file -s <sha>
```

### Working with the Index

The index (`.git/index`) is Git's staging area:

```bash
# Stage a file
python -m pygit add file.txt

# View staged changes
python -m pygit status
```

The index stores:
- File paths
- File metadata (timestamps, size, permissions)
- SHA-1 hashes of content
- Stage information (for merges)

## Examples

### Example 1: Simple Project

```bash
# Initialize
mkdir myproject
cd myproject
python -m pygit init

# Create files
cat > main.py << EOF
def main():
    print("Hello, PyGit!")

if __name__ == "__main__":
    main()
EOF

cat > README.md << EOF
# My Project
A simple Python project.
EOF

# Stage and commit
python -m pygit add main.py README.md
python -m pygit commit -m "Initial commit"

# View history
python -m pygit log
```

### Example 2: Multiple Commits

```bash
# First commit
echo "Version 1" > version.txt
python -m pygit add version.txt
python -m pygit commit -m "Add version file"

# Second commit
echo "Version 2" > version.txt
python -m pygit add version.txt
python -m pygit commit -m "Update version to 2"

# Third commit
echo "# Documentation" > DOCS.md
python -m pygit add DOCS.md
python -m pygit commit -m "Add documentation"

# View history
python -m pygit log --oneline
```

### Example 3: Exploring Internals

```bash
# Initialize repo
python -m pygit init

# Create a blob manually
echo "Hello, World!" > test.txt
SHA=$(python -m pygit hash-object -w test.txt)
echo "Blob SHA: $SHA"

# Inspect the blob
python -m pygit cat-file -t $SHA  # Type: blob
python -m pygit cat-file -s $SHA  # Size: 14
python -m pygit cat-file -p $SHA  # Content: Hello, World!

# Check object storage
ls -la .git/objects/${SHA:0:2}/${SHA:2}
```

## Understanding PyGit's Internals

### Object Types

#### Blob
Stores raw file content:
```
blob 14\0Hello, World!
```

#### Tree
Stores directory listing:
```
100644 README.md\0[20-byte SHA-1]
100755 script.sh\0[20-byte SHA-1]
040000 src\0[20-byte SHA-1]
```

#### Commit
Stores snapshot + metadata:
```
tree a1b2c3d...
parent e4f5g6h...
author Name <email> 1234567890 +0000
committer Name <email> 1234567890 +0000

Commit message
```

### The Three Trees

PyGit (like Git) works with three "trees":

1. **HEAD** - Last committed snapshot
2. **Index** - Staged snapshot (next commit)
3. **Working Directory** - Current files

Commands move data between these:

```
Working Dir  →(add)→  Index  →(commit)→  HEAD
     ↑                  ↑                   ↑
     └────────────────(checkout)───────────┘
```

### Content-Addressable Storage

Every object is stored by its SHA-1 hash:

```
SHA-1("blob 14\0Hello, World!") = 8ab686ea...

Stored at: .git/objects/8a/b686ea...
```

Benefits:
- **Integrity**: Hash verifies content
- **Deduplication**: Same content = same hash = stored once
- **Immutability**: Can't change without changing hash

### The Merkle DAG

Git's history is a Directed Acyclic Graph where each commit contains hashes of its children:

```
Commit A (root)
    ↓
Commit B (parent: A)
    ↓
Commit C (parent: B)
```

Changing any file changes:
1. Blob hash (file content changed)
2. Tree hash (directory contains different blob)
3. Commit hash (points to different tree)
4. All descendant commit hashes

This provides **cryptographic verification** of history.

## Command Reference

### Porcelain (High-level)

| Command | Description |
|---------|-------------|
| `init [path]` | Initialize a repository |
| `add <files>` | Stage files to index |
| `commit -m <msg>` | Create a commit |
| `status` | Show working tree status |
| `log [--oneline] [-n N]` | Show commit history |

### Plumbing (Low-level)

| Command | Description |
|---------|-------------|
| `hash-object [-w] <file>` | Create blob object |
| `cat-file -p <sha>` | Show object content |
| `cat-file -t <sha>` | Show object type |
| `cat-file -s <sha>` | Show object size |

## Tips & Tricks

### View Raw Objects

Objects are stored compressed. To view them:

```bash
# Get SHA from a commit
SHA=$(python -m pygit log --oneline | head -1 | awk '{print $1}')

# Decompress and view
python3 << EOF
import zlib
with open('.git/objects/${SHA:0:2}/${SHA:2}', 'rb') as f:
    data = zlib.decompress(f.read())
    print(data)
EOF
```

### Explore the Index

The index is a binary file. View it with:

```bash
python3 << EOF
from pygit.index.index import read_index

index = read_index('.')
for entry in index.entries:
    print(f"{entry.mode:06o} {entry.sha[:7]} {entry.path}")
EOF
```

### Count Objects

```bash
# Count all objects
find .git/objects -type f | grep -v pack | wc -l

# List all objects
find .git/objects -type f | grep -v pack | while read f; do
    dir=$(basename $(dirname $f))
    file=$(basename $f)
    echo "${dir}${file}"
done
```

## Limitations

Current implementation:
- ✅ Create commits
- ✅ View history
- ✅ Stage changes
- ✅ Object database
- ❌ Branching (planned)
- ❌ Merging (planned)
- ❌ Remote operations (planned)
- ❌ Packfiles (planned)

## Troubleshooting

### "not a git repository"

Make sure you've run `python -m pygit init` first.

### "file not found"

Check that the file exists and the path is correct. Use relative paths from the repository root.

### Objects not found

If you get "object not found" errors, the object database may be corrupted. Try re-initializing in a fresh directory.

## Learning Resources

- Read `ARCHITECTURE.md` for internal design
- Read the source code in `pygit/`
- Run `test_pygit.py` to see examples
- Compare with Git: `git cat-file -p <sha>`

## Contributing

This is an educational project! Experiment freely:

1. Add new commands
2. Implement missing features
3. Optimize algorithms
4. Add network protocols

See `ARCHITECTURE.md` for implementation ideas.
